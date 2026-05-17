from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework import status

from users.models import UserRegistrationModel, BlockchainBlock
from users.views import (
    compute_hashes_from_file,
    verify_blockchain,
    is_duplicate_image,
    verify_image,
    add_block,
    load_chain,
)

import cloudinary.uploader


# =====================================================
# USER REGISTER API
# POST /api/register/
# =====================================================

@api_view(['POST'])
@parser_classes([JSONParser, FormParser])
def api_register(request):
    data = request.data
    required = ['name', 'loginid', 'password', 'mobile', 'email', 'locality', 'address', 'city', 'state']
    for field in required:
        if not data.get(field):
            return Response({'error': f'{field} is required'}, status=status.HTTP_400_BAD_REQUEST)

    if UserRegistrationModel.objects.filter(loginid=data['loginid']).exists():
        return Response({'error': 'Login ID already exists'}, status=status.HTTP_400_BAD_REQUEST)
    if UserRegistrationModel.objects.filter(email=data['email']).exists():
        return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)
    if UserRegistrationModel.objects.filter(mobile=data['mobile']).exists():
        return Response({'error': 'Mobile already exists'}, status=status.HTTP_400_BAD_REQUEST)

    UserRegistrationModel.objects.create(
        name=data['name'],
        loginid=data['loginid'],
        password=data['password'],
        mobile=data['mobile'],
        email=data['email'],
        locality=data['locality'],
        address=data['address'],
        city=data['city'],
        state=data['state'],
        status='waiting',
    )
    return Response({'message': 'Registration successful. Wait for admin activation.'}, status=status.HTTP_201_CREATED)


# =====================================================
# USER LOGIN API
# POST /api/login/
# =====================================================

@api_view(['POST'])
def api_login(request):
    loginid = request.data.get('loginid')
    password = request.data.get('password')

    try:
        user = UserRegistrationModel.objects.get(loginid=loginid, password=password)
        if user.status == 'activated':
            # Store session
            request.session['id'] = user.id
            request.session['loggeduser'] = user.name
            request.session['loginid'] = loginid
            request.session['email'] = user.email
            return Response({
                'message': 'Login successful',
                'user': {'id': user.id, 'name': user.name, 'loginid': user.loginid, 'email': user.email}
            })
        else:
            return Response({'error': 'Account not activated. Contact admin.'}, status=status.HTTP_403_FORBIDDEN)
    except UserRegistrationModel.DoesNotExist:
        return Response({'error': 'Invalid Login ID or Password'}, status=status.HTTP_401_UNAUTHORIZED)


# =====================================================
# ADMIN LOGIN API
# POST /api/admin/login/
# =====================================================

@api_view(['POST'])
def api_admin_login(request):
    login_id = request.data.get('login_id')
    password = request.data.get('password')
    if login_id == 'admin' and password == 'admin':
        request.session['is_admin'] = True
        return Response({'message': 'Admin login successful'})
    return Response({'error': 'Invalid admin credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# =====================================================
# LIST ALL REGISTERED USERS (Admin only)
# GET /api/admin/users/
# =====================================================

@api_view(['GET'])
def api_admin_users(request):
    users = UserRegistrationModel.objects.all().values(
        'id', 'name', 'loginid', 'email', 'mobile', 'city', 'state', 'status'
    )
    return Response(list(users))


# =====================================================
# ACTIVATE USER (Admin only)
# POST /api/admin/activate/
# =====================================================

@api_view(['POST'])
def api_activate_user(request):
    uid = request.data.get('uid')
    if not uid:
        return Response({'error': 'uid required'}, status=status.HTTP_400_BAD_REQUEST)
    updated = UserRegistrationModel.objects.filter(id=uid).update(status='activated')
    if updated:
        return Response({'message': f'User {uid} activated'})
    return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


# =====================================================
# UPLOAD IMAGE API
# POST /api/upload/
# =====================================================

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def api_upload(request):
    user = request.data.get('user')
    image_file = request.FILES.get('image')

    if not user or not image_file:
        return Response({'error': 'Image and user title are required'}, status=status.HTTP_400_BAD_REQUEST)

    is_valid, msg = verify_blockchain()
    if not is_valid:
        return Response({'error': msg}, status=status.HTTP_400_BAD_REQUEST)

    hashes = compute_hashes_from_file(image_file)
    is_duplicate, existing_block, duplicate_type = is_duplicate_image(hashes)

    if is_duplicate:
        return Response({
            'error': 'This exact image is already registered!' if duplicate_type == 'exact'
                     else 'This image is visually similar to an existing registered image!',
            'owner': existing_block['data']['user'],
            'timestamp': existing_block['timestamp'],
        }, status=status.HTTP_409_CONFLICT)

    image_file.seek(0)
    upload_result = cloudinary.uploader.upload(image_file, folder='watermarked_images')
    image_url = upload_result['secure_url']

    block = add_block({'user': user, 'hashes': hashes, 'image_url': image_url})

    return Response({
        'message': 'Image registered successfully',
        'image_url': image_url,
        'owner': user,
        'timestamp': block['timestamp'],
        'sha256': hashes['sha256'],
    }, status=status.HTTP_201_CREATED)


# =====================================================
# VERIFY IMAGE API
# POST /api/verify/
# =====================================================

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def api_verify(request):
    image_file = request.FILES.get('image')
    if not image_file:
        return Response({'error': 'Image is required'}, status=status.HTTP_400_BAD_REQUEST)

    hashes = compute_hashes_from_file(image_file)
    image_file.seek(0)

    upload_result = cloudinary.uploader.upload(image_file, folder='verified_images')
    uploaded_image_url = upload_result['secure_url']

    result, block, similarity = verify_image(hashes)

    return Response({
        'status': result,
        'uploaded_image_url': uploaded_image_url,
        'owner': block['data']['user'] if block else None,
        'timestamp': block['timestamp'] if block else None,
        'similarity': similarity,
        'sha256': block['data']['hashes']['sha256'] if block else None,
        'phash': block['data']['hashes']['phash'] if block else None,
        'dhash': block['data']['hashes']['dhash'] if block else None,
    })


# =====================================================
# VIEW BLOCKCHAIN API
# GET /api/blockchain/
# =====================================================

@api_view(['GET'])
def api_blockchain(request):
    chain = load_chain()
    is_valid, message = verify_blockchain()
    return Response({'chain': chain, 'is_valid': is_valid, 'message': message})
