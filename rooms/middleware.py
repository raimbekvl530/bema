from django.shortcuts import redirect

class AdminRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        return response
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.user.is_authenticated and request.user.is_staff:
            if request.path == '/':
                pass
            elif request.path == '/accounts/profile/':
                pass
            elif request.path.startswith('/admin/'):
                pass
            elif request.path.startswith('/rooms/admin/'):
                pass
        return None