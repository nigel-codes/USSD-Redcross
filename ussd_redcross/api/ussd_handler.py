import frappe
from datetime import datetime
from werkzeug.wrappers import Response
import json


@frappe.whitelist(allow_guest=True, methods=["POST"])
def ussd_callback():
    """CBS USSD callback handler"""
    try:
        frappe.set_user("Administrator")
        import urllib.parse

        if hasattr(frappe.local, 'request') and hasattr(frappe.local.request, 'data'):
            raw_body = frappe.local.request.data
            if isinstance(raw_body, bytes):
                raw_body = raw_body.decode('utf-8')

            parsed_data = urllib.parse.parse_qs(raw_body)
            session_id = parsed_data.get('sessionId', [''])[0]
            service_code = parsed_data.get('serviceCode', [''])[0]
            phone_number = parsed_data.get('phoneNumber', [''])[0].replace('+', '')
            text = parsed_data.get('text', [''])[0]
        else:
            return Response(
                response="END Unable to process request data.",
                status=200,
                headers={'Content-Type': 'text/plain'}
            )

        response_text = process_ussd_flow(session_id, phone_number, text, service_code)

        return Response(
            response=response_text,
            status=200,
            headers={'Content-Type': 'text/plain'}
        )

    except Exception as e:
        frappe.log_error(f"USSD Error: {str(e)}", "USSD Error")
        return Response(
            response="END System temporarily unavailable.",
            status=200,
            headers={'Content-Type': 'text/plain'}
        )


def process_ussd_flow(session_id, phone_number, text, service_code):
    """Main flow processor"""
    try:
        session = get_or_create_session(session_id, phone_number, service_code, text)

        if not getattr(session, 'is_authenticated', False):
            auth_result = handle_authentication_flow(session, text)

            if auth_result is None:
                pass  # Continue to menu processing
            else:
                return auth_result

        # Strip auth inputs once here
        clean_text = strip_auth_inputs(text)
        return handle_menu_flow(session, clean_text)

    except Exception as e:
        frappe.log_error(f"Flow Error: {str(e)}", "USSD Flow Error")
        import traceback
        frappe.log_error(traceback.format_exc(), "FLOW ERROR TRACE")
        return "END Processing error. Please try again."


def strip_auth_inputs(text):
    """Remove volunteer and village IDs from path"""
    if not text:
        return ''

    parts = text.split('*')

    if len(parts) > 2:
        return '*'.join(parts[2:])

    return ''


def handle_authentication_flow(session, text):
    """Handle volunteer authentication"""
    try:
        parts = text.split('*') if text else []
        num_parts = len(parts)

        if num_parts == 0:
            session.authentication_step = 'volunteer_id'
            session.save(ignore_permissions=True)
            frappe.db.commit()
            return "CON Welcome to CBS\nEnter Volunteer ID:"

        elif num_parts == 1:
            volunteer_id = parts[0]
            session.volunteer_id = volunteer_id
            session.authentication_step = 'village_id'
            session.save(ignore_permissions=True)
            frappe.db.commit()
            return "CON Enter Village ID:"

        elif num_parts >= 2:
            volunteer_id = parts[0]
            village_id = parts[1]

            volunteer = frappe.db.get_value(
                "CBS Volunteer",
                filters={
                    "volunteer_id": volunteer_id,
                    "village_id": village_id,
                    "is_active": 1
                },
                fieldname="volunteer_name"
            )

            if not volunteer:
                return "END Invalid credentials.\nContact supervisor."

            session.volunteer_id = volunteer_id
            session.village_id = village_id
            session.is_authenticated = 1
            session.authentication_step = 'complete'
            session.save(ignore_permissions=True)
            frappe.db.commit()

            if num_parts > 2:
                return None  # Continue to menu processing
            else:
                return get_menu_response('main', 'English')

        return "END Authentication error."

    except Exception as e:
        frappe.log_error(f"Auth Error: {str(e)}", "AUTH ERROR")
        return "END System error."


def handle_menu_flow(session, text):
    """Navigate menus"""
    if not text or text == '':
        return get_menu_response('main', 'English')

    path_parts = text.split('*')
    current_menu_code = 'main'

    for i, choice in enumerate(path_parts):
        if not choice.strip():
            continue

        next_menu = find_menu_by_parent_and_choice(current_menu_code, choice)

        if not next_menu:
            return "END Invalid selection."

        current_menu_code = next_menu['menu_code']
        menu_type = next_menu['menu_type']
        is_final = (i == len(path_parts) - 1)

        if menu_type == 'Input' or is_final:
            return handle_final_menu(session, next_menu, text, path_parts)

    return "END Navigation error."


def find_menu_by_parent_and_choice(parent_code, choice):
    """Find menu by parent and order"""
    try:
        menus = frappe.get_list(
            "USSD Menu",
            filters={
                "parent_menu": parent_code,
                "menu_order": int(choice),
                "language": "English",
                "is_active": 1
            },
            fields=["menu_code", "menu_text", "menu_type", "menu_title"]
        )
        return menus[0] if menus else None

    except Exception as e:
        frappe.log_error(f"FIND ERROR: {str(e)}", "MENU ERROR")
        return None


def handle_final_menu(session, menu_info, full_path, path_parts):
    """Handle final menu"""
    menu_type = menu_info.get('menu_type')
    menu_code = menu_info.get('menu_code')
    menu_text = menu_info.get('menu_text', '')

    store_user_input(session, menu_code, path_parts[-1])

    if menu_type == 'Input':
        menu_depth = count_navigation_depth(menu_code)

        if len(path_parts) > menu_depth:
            case_count = path_parts[-1]

            if not case_count.isdigit():
                return f"CON Invalid number.\n{menu_text}"

            return create_report(session, full_path, menu_code, int(case_count))
        else:
            return f"CON {menu_text}"

    elif menu_type == 'Info':
        return f"END {menu_text}"

    else:
        return f"CON {menu_text}"


def get_menu_response(menu_code, language):
    """Get menu from database"""
    try:
        menu = frappe.get_doc("USSD Menu", {
            "menu_code": menu_code,
            "language": language,
            "is_active": 1
        })
        return f"CON {menu.menu_text}"
    except:
        return "END Menu unavailable."


def create_report(session, full_path, final_menu_code, case_count):
    """Create CBS report - DYNAMIC version using USSD Menu Mapping"""
    try:
        # Parse navigation path (already stripped of auth)
        path_parts = full_path.split('*')[:-1]  # Remove case count

        # Extract menu codes from navigation
        menu_codes = extract_menu_codes_from_path(path_parts)

        frappe.log_error(f"Extracted menu codes: {menu_codes}", "REPORT DEBUG")

        # Build report data from mappings
        report_data = build_report_from_mappings(menu_codes)

        frappe.log_error(f"Report data from mappings: {report_data}", "REPORT DEBUG")

        # Validate required fields
        if 'alert_type' not in report_data or 'alert' not in report_data:
            frappe.log_error(
                f"Missing required fields. Got: {report_data.keys()}",
                "REPORT ERROR"
            )
            return "END Unable to determine alert details. Please contact support."

        # Generate case number
        case_no = generate_case_number()

        # Create report
        report = frappe.new_doc('Reports')
        report.case_no = case_no
        report.volunteer_id = session.volunteer_id
        report.village_id = session.village_id
        report.volunteer_name = frappe.db.get_value(
            'CBS Volunteer', session.volunteer_id, 'volunteer_name'
        ) or ''
        report.village_name = frappe.db.get_value(
            'Village', session.village_id, 'village_name'
        ) or ''
        report.phone_number = session.phone_number
        report.report_date_time = datetime.now()
        report.navigation_path = full_path
        report.cases = case_count

        # Apply mapped fields
        report.alert_type = report_data['alert_type']
        report.alert = report_data['alert']

        # Apply any additional mapped fields
        for field_name, field_value in report_data.items():
            if field_name not in ['alert_type', 'alert']:
                if hasattr(report, field_name):
                    setattr(report, field_name, field_value)

        report.insert(ignore_permissions=True)
        frappe.db.commit()

        frappe.log_error(f"Report created: {report.name}", "REPORT SUCCESS")

        return f"""END Report submitted!

Case No: {case_no}
Alert: {report.alert}
Cases: {case_count}

Thank you."""

    except Exception as e:
        frappe.log_error(f"Report error: {str(e)}", "REPORT ERROR")
        import traceback
        frappe.log_error(traceback.format_exc(), "REPORT TRACE")
        return f"END System error. Please try again."


def extract_menu_codes_from_path(path_parts):
    """
    Extract menu codes by walking through the navigation path

    Args:
        path_parts: List of menu choices (e.g., ['1', '1'])

    Returns:
        List of menu codes that were traversed (e.g., ['human_alert', 'swd_cases'])
    """
    menu_codes = []
    current_parent = 'main'

    for choice in path_parts:
        if not choice or not choice.strip():
            continue

        try:
            # Find the menu at this level
            menu = frappe.db.get_value(
                'USSD Menu',
                filters={
                    'parent_menu': current_parent,
                    'menu_order': int(choice),
                    'is_active': 1
                },
                fieldname=['menu_code', 'menu_title'],
                as_dict=True
            )

            if menu:
                menu_codes.append(menu['menu_code'])
                current_parent = menu['menu_code']
                frappe.log_error(
                    f"Found menu: {menu['menu_code']} (parent={current_parent})",
                    "EXTRACT DEBUG"
                )
            else:
                frappe.log_error(
                    f"No menu found for parent={current_parent}, choice={choice}",
                    "EXTRACT ERROR"
                )
                break
        except Exception as e:
            frappe.log_error(f"Error extracting menu: {str(e)}", "EXTRACT ERROR")
            break

    return menu_codes


def build_report_from_mappings(menu_codes):
    """
    Build report data dictionary from USSD Menu Mappings

    Args:
        menu_codes: List of menu codes traversed (e.g., ['human_alert', 'swd_cases'])

    Returns:
        Dictionary with field names and values (e.g., {'alert_type': 'Human', 'alert': 'SWD'})
    """
    report_data = {}

    for menu_code in menu_codes:
        # Get all mappings for this menu
        mappings = frappe.get_all(
            'USSD Menu Mapping',
            filters={'menu_code': menu_code},
            fields=['field_name', 'field_value', 'menu_code']
        )

        frappe.log_error(
            f"Mappings for {menu_code}: {mappings}",
            "MAPPING DEBUG"
        )

        for mapping in mappings:
            field_name = mapping['field_name']
            field_value = mapping['field_value']

            # If field_value is empty, use menu title as fallback
            if not field_value:
                menu_title = frappe.db.get_value(
                    'USSD Menu', menu_code, 'menu_title'
                )
                field_value = menu_title

            report_data[field_name] = field_value

    return report_data


def generate_case_number():
    """Generate case number"""
    today = datetime.now().strftime('%y%m%d')
    count = frappe.db.count('Reports', {
        'creation': ['>=', datetime.now().replace(hour=0, minute=0, second=0)]
    })
    return f"{today}{count + 1:02d}"


def count_navigation_depth(menu_code):
    """Count menu depth"""
    depth = 0
    current = menu_code

    while current and depth < 10:
        parent = frappe.db.get_value('USSD Menu', {'menu_code': current}, 'parent_menu')
        if parent:
            depth += 1
            current = parent
        else:
            break

    return depth


def get_or_create_session(session_id, phone_number, service_code, text):
    """Manage session"""
    try:
        existing = frappe.db.get_value("USSD Session", session_id, "name")

        if existing:
            session = frappe.get_doc("USSD Session", session_id)
            session.user_input = text
            session.last_activity = datetime.now()
            session.save(ignore_permissions=True)
        else:
            session = frappe.new_doc("USSD Session")
            session.session_id = session_id
            session.phone_number = phone_number
            session.service_code = service_code
            session.user_input = text
            session.language = 'English'
            session.is_authenticated = 0
            session.authentication_step = 'welcome'
            session.volunteer_id = ''
            session.village_id = ''
            session.created_at = datetime.now()
            session.last_activity = datetime.now()
            session.insert(ignore_permissions=True)

        frappe.db.commit()
        return session

    except Exception as e:
        frappe.log_error(f"Session Error: {str(e)}", "SESSION ERROR")
        import traceback
        frappe.log_error(traceback.format_exc(), "SESSION ERROR TRACE")
        raise


def store_user_input(session, menu_code, input_value):
    """Store user input"""
    try:
        record = frappe.new_doc("USSD User Input")
        record.session_id = session.name
        record.phone_number = session.phone_number
        record.menu_code = menu_code
        record.input_value = input_value
        record.timestamp = datetime.now()
        record.insert(ignore_permissions=True)
        frappe.db.commit()
    except:
        pass
