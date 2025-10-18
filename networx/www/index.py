import frappe

def get_context(context):
    """
    Get context for the home page
    """
    context.no_cache = 1
    
    # Page metadata
    context.page_title = "NETWORX - Empowering College Students"
    context.meta_description = "Empowering college students with hackathons, entrepreneurship community, internships, study abroad programs, and networking opportunities."
    
    # Add any dynamic data you want to pass to the template
    context.stats = {
        'students': '10K+',
        'opportunities': '500+',
        'universities': '50+',
        'success_rate': '95%'
    }
    
    return context

# Custom route configuration
def get_route_info():
    return {
        'route': '/',
        'template': 'index.html',
        'controller': 'index'
    }
