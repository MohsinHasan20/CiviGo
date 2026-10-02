import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test.client import Client
import json

def run_tests():
    client = Client()
    with open('test_results.txt', 'w') as f:
        f.write("Testing /api/auth/register...\n")
        resp = client.post('/api/auth/register', {
            'fullName': 'Jane Doe',
            'email': 'jane@example.com',
            'password': 'password123',
            'phone': '1234567890'
        }, content_type='application/json')
        f.write(f"Status: {resp.status_code}\n")
        f.write(f"Response: {resp.content.decode('utf-8')}\n\n")
    
        f.write("Testing /api/auth/login...\n")
        resp = client.post('/api/auth/login', {
            'email': 'jane@example.com',
            'password': 'password123'
        }, content_type='application/json')
        f.write(f"Status: {resp.status_code}\n")
        f.write(f"Response: {resp.content.decode('utf-8')}\n\n")
    
        if resp.status_code == 200:
            token = resp.json().get('token')
            f.write("Testing /api/auth/me...\n")
            resp = client.get('/api/auth/me', HTTP_AUTHORIZATION=f'Bearer {token}')
            f.write(f"Status: {resp.status_code}\n")
            f.write(f"Response: {resp.content.decode('utf-8')}\n\n")
            
            f.write("Testing /api/complaints...\n")
            resp = client.get('/api/complaints', HTTP_AUTHORIZATION=f'Bearer {token}')
            f.write(f"Status: {resp.status_code}\n")
            f.write(f"Response: {resp.content.decode('utf-8')}\n\n")
        
        f.write("Finished testing.\n")

if __name__ == '__main__':
    run_tests()
