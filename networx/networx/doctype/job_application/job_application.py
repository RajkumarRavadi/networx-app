# Copyright (c) 2024, Rajkumar Ravadi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now

class JobApplication(Document):
    def validate(self):
        self.validate_duplicate_application()
        
        if not self.application_date:
            self.application_date = frappe.utils.today()
    
    def validate_duplicate_application(self):
        """Prevent duplicate applications for the same job"""
        existing = frappe.db.exists("Job Application", {
            "job": self.job,
            "applicant": self.applicant,
            "name": ["!=", self.name]
        })
        
        if existing:
            frappe.throw(_("You have already applied for this job"))
    
    def on_update(self):
        self.notify_status_change()
    
    def notify_status_change(self):
        """Send notification on status change"""
        if self.has_value_changed("status"):
            # Send email notification to applicant
            frappe.sendmail(
                recipients=[self.applicant_email],
                subject=f"Application Status Update - {self.job_title}",
                message=f"Your application status has been updated to: {self.status}"
            )

@frappe.whitelist()
def get_my_applications():
    """Get applications for current user"""
    return frappe.get_all(
        "Job Application",
        filters={"applicant": frappe.session.user},
        fields=["name", "job_title", "status", "application_date", "job"],
        order_by="application_date desc"
    )
