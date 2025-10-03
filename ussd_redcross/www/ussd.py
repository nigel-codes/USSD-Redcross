import frappe
from frappe import _
from datetime import datetime
from werkzeug.wrappers import Response


@frappe.whitelist(allow_guest=True, methods=["POST"])
def ussd_callback():
    """
    Generic USSD callback handler
    """
    try:
        frappe.set_user("Administrator")

        # Get request parameters
        data = frappe.local.form_dict
        session_id = data.get('sessionId', '')
        service_code = data.get('serviceCode', '')
        phone_number = data.get('phoneNumber', '').replace('+', '')
        text = data.get('text', '')

        # Log request
        frappe.log_error(f"USSD: {session_id}, {phone_number}, '{text}'", "USSD Request")

        # Create/update session
        session = create_or_update_session(session_id, phone_number, text, service_code)

        # Process request using pure database logic
        response_text = process_ussd_flow(session, text)

        # Return plain text response
        return Response(
            response=response_text,
            status=200,
            headers={'Content-Type': 'text/plain'}
        )

    except Exception as e:
        frappe.log_error(f"USSD Error: {str(e)}", "USSD Error")
        return Response(
            response="END System temporarily unavailable. Please try again later.",
            status=200,
            headers={'Content-Type': 'text/plain'}
        )


def create_or_update_session(session_id, phone_number, text, service_code):
    """
    Create or update USSD session
    """
    try:
        if frappe.db.exists("USSD Session", session_id):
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
            session.language = 'English'  # Default, can be changed
            session.created_at = datetime.now()
            session.last_activity = datetime.now()
            session.status = 'Active'
            session.insert(ignore_permissions=True)

        frappe.db.commit()
        return session
    except Exception as e:
        frappe.log_error(f"Session error: {str(e)}", "USSD Session Error")

        # Return minimal session object
        class MinimalSession:
            def __init__(self):
                self.session_id = session_id
                self.phone_number = phone_number
                self.language = 'English'
                self.user_input = text

        return MinimalSession()


def process_ussd_flow(session, text):
    """
    Process USSD flow
    """
    try:
        # Parse navigation path
        if not text:
            # First request - get root menu
            return get_menu_response('main', session.language)

        # Split input path (e.g., "1*2*3" becomes ["1", "2", "3"])
        path_parts = text.split('*')

        # Navigate through menu hierarchy
        current_menu_code = 'main'

        for i, choice in enumerate(path_parts):
            # Find the next menu based on current menu and choice
            next_menu = get_menu_by_parent_and_choice(current_menu_code, choice, session.language)

            if not next_menu:
                return "END Invalid selection. Please try again later."

            current_menu_code = next_menu.get('menu_code')
            menu_type = next_menu.get('menu_type')

            # Check if this is the final menu in the path
            is_last = (i == len(path_parts) - 1)

            if is_last:
                # This is the final menu - return its content
                response_text = next_menu.get('menu_text', 'Menu not available')

                # Handle special menu types
                if menu_type == 'Action':
                    # Execute action and end session
                    execute_menu_action(session, current_menu_code, text)
                    return f"END {response_text}"
                elif menu_type == 'Info':
                    # Information display - end session
                    return f"END {response_text}"
                elif menu_type == 'Input':
                    # Input required - continue session
                    return f"CON {response_text}"
                else:
                    # Regular menu - continue session
                    return f"CON {response_text}"

        return "END Navigation error. Please try again."

    except Exception as e:
        frappe.log_error(f"Flow processing error: {str(e)}", "USSD Flow Error")
        return "END Processing error. Please try again later."


def get_menu_response(menu_code, language='English'):
    """
    Get menu response from database
    """
    try:
        menu = frappe.get_doc("USSD Menu", {
            "menu_code": menu_code,
            "language": language,
            "is_active": 1
        })
        return f"CON {menu.menu_text}"
    except frappe.DoesNotExistError:
        frappe.log_error(f"Menu not found: {menu_code} in {language}", "USSD Menu Missing")
        return "END Menu temporarily unavailable. Please try again later."


def get_menu_by_parent_and_choice(parent_menu_code, choice, language='English'):
    """
    Get menu by parent and choice number
    """
    try:
        menu = frappe.get_doc("USSD Menu", {
            "parent_menu": parent_menu_code,
            "menu_order": int(choice),
            "language": language,
            "is_active": 1
        })
        return {
            'menu_code': menu.menu_code,
            'menu_text': menu.menu_text,
            'menu_type': menu.menu_type,
            'menu_title': menu.menu_title
        }
    except (frappe.DoesNotExistError, ValueError):
        return None


def execute_menu_action(session, menu_code, full_path):
    """
    Execute actions based on menu code - purely database-driven
    """
    try:
        # Get action configuration from database
        action_config = frappe.get_doc("USSD Menu Action", {
            "menu_code": menu_code,
            "is_active": 1
        })

        # Execute the configured action
        if action_config.action_type == 'Create Record':
            create_record_from_config(session, action_config, full_path)
        elif action_config.action_type == 'Send SMS':
            send_sms_from_config(session, action_config)
        elif action_config.action_type == 'Log Activity':
            log_activity_from_config(session, action_config, full_path)

    except frappe.DoesNotExistError:
        # No action configured - just log the interaction
        frappe.log_error(f"No action configured for menu: {menu_code}", "USSD Action Missing")
    except Exception as e:
        frappe.log_error(f"Action execution error: {str(e)}", "USSD Action Error")


def create_record_from_config(session, action_config, full_path):
    """
    Create record based on action configuration
    """
    try:
        # Create record in the specified DocType
        doc = frappe.new_doc(action_config.target_doctype)
        doc.phone_number = session.phone_number

        # Set fields based on configuration
        if action_config.field_mappings:
            mappings = frappe.parse_json(action_config.field_mappings)
            for field, value in mappings.items():
                # Replace placeholders with actual values
                if value == "{phone_number}":
                    value = session.phone_number
                elif value == "{timestamp}":
                    value = datetime.now()
                elif value == "{user_input}":
                    value = full_path

                setattr(doc, field, value)

        doc.insert(ignore_permissions=True)
        frappe.db.commit()

        frappe.log_error(f"Record created: {doc.name} in {action_config.target_doctype}", "USSD Action Success")

    except Exception as e:
        frappe.log_error(f"Record creation failed: {str(e)}", "USSD Record Error")


def send_sms_from_config(session, action_config):
    """
    Send SMS based on configuration
    """
    # Implementation for SMS sending would go here
    frappe.log_error(f"SMS action triggered for {session.phone_number}", "USSD SMS Action")


def log_activity_from_config(session, action_config, full_path):
    """
    Log activity based on configuration
    """
    try:
        log = frappe.new_doc("Communication")
        log.communication_type = "USSD"
        log.phone_no = session.phone_number
        log.content = f"{action_config.log_message}: {full_path}"
        log.communication_date = datetime.now()
        log.insert(ignore_permissions=True)
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"Activity logging failed: {str(e)}", "USSD Log Error")
