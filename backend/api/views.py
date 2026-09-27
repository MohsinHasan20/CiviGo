from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.contrib.auth.hashers import make_password, check_password
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Department, Complaint, Attachment, ComplaintUpdate, Feedback
from .serializers import UserSerializer, DepartmentSerializer, ComplaintSerializer
from django.db.models import Count, Q
from django.utils import timezone

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    refresh.payload['role'] = user.role
    return str(refresh.access_token)

# Auth
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')
    try:
        user = User.objects.get(email=email)
        if not user.active or not user.check_password(password):
            return Response({'message': 'Invalid email or password'}, status=status.HTTP_401_UNAUTHORIZED)
        token = get_tokens_for_user(user)
        return Response({'token': token, 'user': UserSerializer(user).data})
    except User.DoesNotExist:
        return Response({'message': 'Invalid email or password'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    data = request.data
    if not data.get('fullName') or not data.get('email') or not data.get('password'):
        return Response({'message': 'Name, email and password are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(email=data.get('email')).exists():
        return Response({'message': 'A record with that value already exists'}, status=status.HTTP_409_CONFLICT)
        
    user = User.objects.create_user(
        email=data.get('email'),
        password=data.get('password'),
        full_name=data.get('fullName'),
        phone=data.get('phone'),
        ward=data.get('ward'),
        address=data.get('address'),
        pincode=data.get('pincode'),
        role='CITIZEN'
    )
    token = get_tokens_for_user(user)
    return Response({'token': token, 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_me(request):
    return Response(UserSerializer(request.user).data)

# Departments
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def departments(request):
    if request.method == 'GET':
        deps = Department.objects.all().order_by('name')
        return Response(DepartmentSerializer(deps, many=True).data)
    elif request.method == 'POST':
        if request.user.role != 'ADMIN':
            return Response({'message': 'You do not have permission to perform this action'}, status=status.HTTP_403_FORBIDDEN)
        serializer = DepartmentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_department(request, pk):
    if request.user.role != 'ADMIN':
        return Response({'message': 'You do not have permission to perform this action'}, status=status.HTTP_403_FORBIDDEN)
    try:
        dep = Department.objects.get(pk=pk)
    except Department.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    serializer = DepartmentSerializer(dep, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Users
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_me(request):
    user = request.user
    user.full_name = request.data.get('fullName', user.full_name)
    user.phone = request.data.get('phone', user.phone)
    user.ward = request.data.get('ward', user.ward)
    user.address = request.data.get('address', user.address)
    user.pincode = request.data.get('pincode', user.pincode)
    user.save()
    return Response(UserSerializer(user).data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_password(request):
    user = request.user
    if not user.check_password(request.data.get('currentPassword')):
        return Response({'message': 'Your current password is incorrect'}, status=status.HTTP_400_BAD_REQUEST)
    user.set_password(request.data.get('newPassword'))
    user.save()
    return Response({'success': True})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def users_list(request):
    if request.user.role != 'ADMIN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    users = User.objects.all().order_by('full_name')
    if request.query_params.get('role'):
        users = users.filter(role=request.query_params.get('role'))
    return Response(UserSerializer(users, many=True).data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def toggle_user_active(request, pk):
    if request.user.role != 'ADMIN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    try:
        user = User.objects.get(pk=pk)
        user.active = not user.active
        user.save()
        return Response(UserSerializer(user).data)
    except User.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_officer(request):
    if request.user.role != 'ADMIN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    data = request.data
    try:
        department = Department.objects.get(pk=data.get('departmentId')) if data.get('departmentId') else None
    except Department.DoesNotExist:
        department = None
        
    user = User.objects.create_user(
        email=data.get('email'),
        password=data.get('password', 'Officer@123'),
        full_name=data.get('fullName'),
        phone=data.get('phone'),
        department=department,
        designation=data.get('designation'),
        role='OFFICER'
    )
    return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_officer(request, pk):
    if request.user.role != 'ADMIN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
        
    data = request.data
    user.full_name = data.get('fullName', user.full_name)
    user.email = data.get('email', user.email)
    user.phone = data.get('phone', user.phone)
    user.designation = data.get('designation', user.designation)
    if data.get('departmentId'):
        try:
            user.department = Department.objects.get(pk=data.get('departmentId'))
        except Department.DoesNotExist:
            pass
    if data.get('password'):
        user.set_password(data.get('password'))
    user.save()
    return Response(UserSerializer(user).data)

# Complaints
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def complaints(request):
    if request.method == 'GET':
        complaints = Complaint.objects.all().order_by('-created_at')
        if request.user.role == 'CITIZEN':
            complaints = complaints.filter(citizen=request.user)
        if request.query_params.get('status'):
            complaints = complaints.filter(status=request.query_params.get('status'))
        if request.query_params.get('priority'):
            complaints = complaints.filter(priority=request.query_params.get('priority'))
        if request.query_params.get('category'):
            complaints = complaints.filter(category=request.query_params.get('category'))
        if request.query_params.get('departmentId'):
            complaints = complaints.filter(department_id=request.query_params.get('departmentId'))
        search = request.query_params.get('search')
        if search:
            complaints = complaints.filter(Q(title__icontains=search) | Q(description__icontains=search))
            
        return Response(ComplaintSerializer(complaints, many=True).data)
        
    elif request.method == 'POST':
        if request.user.role != 'CITIZEN':
            return Response(status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        c = Complaint.objects.create(
            title=data.get('title'),
            description=data.get('description'),
            category=data.get('category'),
            priority=data.get('priority', 'MEDIUM'),
            ward=data.get('ward'),
            landmark=data.get('landmark'),
            pincode=data.get('pincode'),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            citizen=request.user,
            status='SUBMITTED'
        )
        ComplaintUpdate.objects.create(
            complaint=c,
            to_status='SUBMITTED',
            remark='Complaint submitted by citizen.',
            by_user_id=request.user.id,
            by_name=request.user.full_name,
            by_role=request.user.role
        )
        
        # Handle files
        from django.core.files.storage import default_storage
        files = request.FILES.getlist('files')
        for f in files:
            file_name = default_storage.save(f.name, f)
            url = f'/api/files/{file_name}'
            Attachment.objects.create(
                complaint=c,
                file_name=file_name,
                content_type=f.content_type,
                size=f.size,
                url=url
            )
            
        return Response(ComplaintSerializer(c).data, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def complaint_detail(request, pk):
    try:
        c = Complaint.objects.get(pk=pk)
    except Complaint.DoesNotExist:
        return Response({'message': 'Complaint not found'}, status=status.HTTP_404_NOT_FOUND)
        
    if request.user.role == 'CITIZEN' and c.citizen.id != request.user.id:
        return Response({'message': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
    
    return Response(ComplaintSerializer(c).data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_complaint_status(request, pk):
    if request.user.role not in ['OFFICER', 'ADMIN']:
        return Response(status=status.HTTP_403_FORBIDDEN)
        
    try:
        c = Complaint.objects.get(pk=pk)
    except Complaint.DoesNotExist:
        return Response({'message': 'Complaint not found'}, status=status.HTTP_404_NOT_FOUND)
        
    to_status = request.data.get('toStatus')
    remark = request.data.get('resolutionNote') or request.data.get('remark') or 'Status updated.'
    
    if to_status and to_status != c.status:
        from_status = c.status
        c.status = to_status
        if to_status == 'RESOLVED':
            c.resolved_at = timezone.now()
        c.save()
        
        ComplaintUpdate.objects.create(
            complaint=c,
            from_status=from_status,
            to_status=to_status,
            remark=remark,
            by_user_id=request.user.id,
            by_name=request.user.full_name,
            by_role=request.user.role
        )
        
    # Handle files
    from django.core.files.storage import default_storage
    files = request.FILES.getlist('files')
    for f in files:
        file_name = default_storage.save(f.name, f)
        url = f'/api/files/{file_name}'
        Attachment.objects.create(
            complaint=c,
            file_name=file_name,
            content_type=f.content_type,
            size=f.size,
            url=url
        )
        
    return Response(ComplaintSerializer(c).data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_complaint_priority(request, pk):
    if request.user.role not in ['OFFICER', 'ADMIN']:
        return Response(status=status.HTTP_403_FORBIDDEN)
    try:
        c = Complaint.objects.get(pk=pk)
        c.priority = request.data.get('priority')
        c.save()
        return Response(ComplaintSerializer(c).data)
    except Complaint.DoesNotExist:
        return Response({'message': 'Complaint not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def assign_complaint(request, pk):
    if request.user.role != 'ADMIN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    try:
        c = Complaint.objects.get(pk=pk)
        officer = User.objects.get(pk=request.data.get('officerId'), role='OFFICER', is_active=True)
        c.assigned_officer = officer
        c.department = officer.department
        if c.status in ['SUBMITTED', 'UNDER_REVIEW']:
            c.status = 'ASSIGNED'
        c.save()
        return Response(ComplaintSerializer(c).data)
    except Complaint.DoesNotExist:
        return Response({'message': 'Complaint not found'}, status=status.HTTP_404_NOT_FOUND)
    except User.DoesNotExist:
        return Response({'message': 'Selected officer does not exist'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_feedback(request, pk):
    if request.user.role != 'CITIZEN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    try:
        c = Complaint.objects.get(pk=pk, citizen=request.user)
    except Complaint.DoesNotExist:
        return Response({'message': 'You can only rate your own complaints'}, status=status.HTTP_403_FORBIDDEN)
        
    feedback, created = Feedback.objects.update_or_create(
        complaint=c,
        defaults={
            'citizen': request.user,
            'citizen_name': request.user.full_name,
            'rating': request.data.get('rating'),
            'comment': request.data.get('comment')
        }
    )
    return Response(FeedbackSerializer(feedback).data)

# Analytics
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_overview(request):
    if request.user.role != 'ADMIN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    total = Complaint.objects.count()
    pending = Complaint.objects.filter(status__in=['SUBMITTED','UNDER_REVIEW','ASSIGNED','IN_PROGRESS']).count()
    resolved = Complaint.objects.filter(status__in=['RESOLVED','CLOSED']).count()
    by_status = list(Complaint.objects.values('status').annotate(value=Count('id')).values('status', 'value'))
    for s in by_status:
        s['name'] = s.pop('status')
    
    return Response({
        'totals': {
            'total': total,
            'pending': pending,
            'resolved': resolved,
            'resolutionRate': round((resolved/total)*100) if total else 0
        },
        'byStatus': by_status,
        'byCategory': [], 'byPriority': [], 'byWard': [], 'byDepartment': [], 'trend': [], 'priorityMeta': {}
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_officer(request):
    if request.user.role != 'OFFICER':
        return Response(status=status.HTTP_403_FORBIDDEN)
    qs = Complaint.objects.filter(assigned_officer=request.user)
    return Response({
        'assigned': qs.count(),
        'inProgress': qs.filter(status='IN_PROGRESS').count(),
        'resolved': qs.filter(status__in=['RESOLVED','CLOSED']).count(),
        'pending': qs.filter(status__in=['ASSIGNED','IN_PROGRESS']).count(),
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_citizen(request):
    if request.user.role != 'CITIZEN':
        return Response(status=status.HTTP_403_FORBIDDEN)
    qs = Complaint.objects.filter(citizen=request.user)
    return Response({
        'total': qs.count(),
        'open': qs.exclude(status__in=['RESOLVED','CLOSED']).count(),
        'resolved': qs.filter(status__in=['RESOLVED','CLOSED']).count(),
        'awaitingFeedback': 0
    })
