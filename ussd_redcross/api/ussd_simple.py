import frappe

@frappe.whitelist(allow_guest=True, methods=["POST"])
def callback():
    try:
        # Get POST data
        data = frappe.local.form_dict
        text = data.get('text', '')
        
        if not text:
            return "CON Welcome to Red Cross Kenya\n1. Emergency\n2. Health\n8. Contact"
        elif text == '1':
            return "CON Emergency Services\n1. Report\n2. Ambulance"
        elif text == '8':
            return "END Contact: 1199"
        else:
            return f"CON You entered: {text}"
            
    except Exception as e:
        return f"END Error: {str(e)}"
