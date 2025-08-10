# Copyright (c) 2024, Rajkumar Ravadi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now

class JobOpportunity(Document):
    def validate(self):
        if not self.posted_date:
            self.posted_date = frappe.utils.today()
        
        if not self.posted_by:
            self.posted_by = frappe.session.user
    
    def on_update(self):
        self.update_search_index()
    
    def update_search_index(self):
        """Update search index for better searchability"""
        search_text = f"{self.job_title} {self.company_name} {self.location} {self.type}"
        if self.skills_required:
            search_text += f" {self.skills_required}"
        # Store search text for indexing if needed

@frappe.whitelist()
def get_job_stats():
    """Get job statistics for dashboard"""
    return {
        "total_jobs": frappe.db.count("Job Opportunity"),
        "open_jobs": frappe.db.count("Job Opportunity", {"status": "Open"}),
        "total_applications": frappe.db.count("Job Application")
    }
