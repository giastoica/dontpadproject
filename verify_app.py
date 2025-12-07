import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from apps.links.models import Link

def verify_app():
    print("Starting verification...")
    User = get_user_model()
    
    # 1. Create User
    username = 'testuser'
    password = 'password123'
    if User.objects.filter(username=username).exists():
        User.objects.filter(username=username).delete()
    
    user = User.objects.create_user(username=username, password=password)
    print(f"Created user: {username}")
    
    c = Client()
    
    # 2. Login
    logged_in = c.login(username=username, password=password)
    if not logged_in:
        print("FAIL: Login failed")
        return
    print("Login successful")
    
    # 3. Create Link via POST to dashboard
    response = c.post('/dashboard/', {
        'title': 'My Google',
        'url': 'https://google.com',
        'is_active': 'on'
    })
    
    if response.status_code != 302: # Should redirect on success
        print(f"FAIL: Create link failed, status {response.status_code}")
        if 'form' in response.context:
            print(f"Form errors: {response.context['form'].errors}")
        # print(response.content.decode()) # Comment out huge dump
    else:
        print("Link creation (POST) successful (redirected)")
        
    # Verify persistence
    link = Link.objects.get(title='My Google', user=user)
    print(f"Link persisted: {link}")
    
    # 4. Check Dashboard contains link
    response = c.get('/dashboard/')
    content = response.content.decode()
    if 'My Google' in content and 'https://google.com' in content:
        print("PASS: Dashboard validation")
    else:
        print("FAIL: Link not found on dashboard")
        
    # 5. Check Public Profile
    response = c.get(f'/{username}/')
    if response.status_code == 200:
        content = response.content.decode()
        if 'My Google' in content:
             print("PASS: Public profile validation")
        else:
             print("FAIL: Link not found on public profile")
    else:
        print(f"FAIL: Public profile returned {response.status_code}")
        
    # 6. Delete Link
    response = c.post(f'/link/{link.id}/delete/')
    if response.status_code == 302:
        if not Link.objects.filter(id=link.id).exists():
            print("PASS: Delete validation")
        else:
            print("FAIL: Link still exists after delete")
            
    print("Verification complete.")

if __name__ == '__main__':
    verify_app()
