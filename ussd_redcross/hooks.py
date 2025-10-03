app_name = "ussd_redcross"
app_title = "USSD Red Cross"
app_publisher = "Nigel"
app_description = "Red Cross Kenya USSD Menu System"
app_email = "nigelnathan2@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "ussd_redcross",
# 		"logo": "/assets/ussd_redcross/logo.png",
# 		"title": "USSD Red Cross",
# 		"route": "/ussd_redcross",
# 		"has_permission": "ussd_redcross.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ussd_redcross/css/ussd_redcross.css"
# app_include_js = "/assets/ussd_redcross/js/ussd_redcross.js"

# include js, css files in header of web template
# web_include_css = "/assets/ussd_redcross/css/ussd_redcross.css"
# web_include_js = "/assets/ussd_redcross/js/ussd_redcross.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ussd_redcross/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "ussd_redcross/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "ussd_redcross.utils.jinja_methods",
# 	"filters": "ussd_redcross.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ussd_redcross.install.before_install"
# after_install = "ussd_redcross.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "ussd_redcross.uninstall.before_uninstall"
# after_uninstall = "ussd_redcross.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ussd_redcross.utils.before_app_install"
# after_app_install = "ussd_redcross.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ussd_redcross.utils.before_app_uninstall"
# after_app_uninstall = "ussd_redcross.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ussd_redcross.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"ussd_redcross.tasks.all"
# 	],
# 	"daily": [
# 		"ussd_redcross.tasks.daily"
# 	],
# 	"hourly": [
# 		"ussd_redcross.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ussd_redcross.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ussd_redcross.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "ussd_redcross.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "ussd_redcross.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ussd_redcross.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ussd_redcross.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ussd_redcross.utils.before_request"]
# after_request = ["ussd_redcross.utils.after_request"]

# Job Events
# ----------
# before_job = ["ussd_redcross.utils.before_job"]
# after_job = ["ussd_redcross.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"ussd_redcross.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Website route for USSD webhook
website_route_rules = [
    {"from_route": "/api/method/ussd_redcross.api.ussd_handler.ussd_callback", "to_route": "ussd_redcross.api.ussd_handler.ussd_callback"},
]
