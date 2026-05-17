from django.shortcuts import render
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import UserRegistrationModel
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

import os
import json
import hashlib
import imagehash
import tempfile
from PIL import Image
import cloudinary.uploader


# =====================================================
# USER REGISTRATION
# =====================================================

def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration Successful')
            form = UserRegistrationForm()
        else:
            messages.error(request, 'Email or Mobile Already Exists')
    else:
        form = UserRegistrationForm()

    return render(request, 'UserRegistrations.html', {'form': form})


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')

        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)

            if user.status == "activated":
                request.session['id'] = user.id
                request.session['loggeduser'] = user.name
                request.session['loginid'] = loginid
                request.session['email'] = user.email
                return render(request, 'users/UserHomePage.html')
            else:
                messages.error(request, 'Account Not Activated')

        except UserRegistrationModel.DoesNotExist:
            messages.error(request, 'Invalid Login ID or Password')

    return render(request, 'UserLogin.html')


def UserHome(request):
    return render(request, 'users/UserHomePage.html')


# =====================================================
# BLOCKCHAIN CONFIG
# =====================================================

LEDGER_FILE = os.path.join(settings.BASE_DIR, 'users', 'blockchain.json')


# =====================================================
# HASH FUNCTIONS
# =====================================================

def compute_hashes_from_file(uploaded_file):
    temp = tempfile.NamedTemporaryFile(delete=False)

    for chunk in uploaded_file.chunks():
        temp.write(chunk)

    temp.close()

    with open(temp.name, "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()

    phash = str(imagehash.phash(Image.open(temp.name)))
    dhash = str(imagehash.dhash(Image.open(temp.name)))

    os.remove(temp.name)

    # Reset pointer for Cloudinary
    uploaded_file.seek(0)

    return {
        "sha256": sha256,
        "phash": phash,
        "dhash": dhash
    }


# =====================================================
# BLOCKCHAIN FUNCTIONS
# =====================================================

def load_chain():
    if not os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, 'w') as f:
            json.dump([], f)

    with open(LEDGER_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_chain(chain):
    with open(LEDGER_FILE, 'w') as f:
        json.dump(chain, f, indent=4)


def add_block(data):
    chain = load_chain()
    previous_hash = chain[-1]["hash"] if chain else "0"

    block = {
        "index": len(chain),
        "timestamp": timezone.localtime().strftime("%d-%m-%Y %I:%M %p"),
        "data": data,
        "previous_hash": previous_hash
    }

    block["hash"] = hashlib.sha256(
        json.dumps(block, sort_keys=True).encode()
    ).hexdigest()

    chain.append(block)
    save_chain(chain)
    return block


# =====================================================
# BLOCKCHAIN INTEGRITY CHECK
# =====================================================

def verify_blockchain():
    chain = load_chain()

    for i in range(len(chain)):
        block = chain[i]
        temp_block = block.copy()
        stored_hash = temp_block.pop("hash")

        recalculated_hash = hashlib.sha256(
            json.dumps(temp_block, sort_keys=True).encode()
        ).hexdigest()

        if stored_hash != recalculated_hash:
            return False, f"⚠ Block {i} has been modified!"

        if i > 0 and block["previous_hash"] != chain[i - 1]["hash"]:
            return False, f"⚠ Blockchain broken at block {i}!"

    return True, "Blockchain is secure."


# =====================================================
# SIMILARITY FUNCTION
# =====================================================

def calculate_similarity(h1, h2):
    hash1 = imagehash.hex_to_hash(h1)
    hash2 = imagehash.hex_to_hash(h2)
    distance = hash1 - hash2
    return round((1 - distance / 64) * 100, 2)


# =====================================================
# DUPLICATE CHECK
# =====================================================

def is_duplicate_image(hashes):
    chain = load_chain()

    for block in chain:
        stored = block["data"]["hashes"]

        # Exact duplicate
        if hashes["sha256"] == stored["sha256"]:
            return True, block, "exact"

        # Strong similarity duplicate
        phash_sim = calculate_similarity(hashes["phash"], stored["phash"])
        dhash_sim = calculate_similarity(hashes["dhash"], stored["dhash"])
        avg = (phash_sim + dhash_sim) / 2

        if avg >= 92:
            return True, block, "similar"

    return False, None, None


# =====================================================
# VERIFY IMAGE
# =====================================================

def verify_image(hashes):
    chain = load_chain()

    for block in chain:
        stored = block["data"]["hashes"]

        if hashes["sha256"] == stored["sha256"]:
            return "exact", block, 100

        phash_sim = calculate_similarity(hashes["phash"], stored["phash"])
        dhash_sim = calculate_similarity(hashes["dhash"], stored["dhash"])
        avg = (phash_sim + dhash_sim) / 2

        if avg >= 85:
            return "similar", block, round(avg, 2)

    return "not_found", None, 0


# =====================================================
# UPLOAD
# =====================================================

@csrf_exempt
def upload_page(request):
    if request.method == "POST":
        try:
            is_valid, message = verify_blockchain()
            if not is_valid:
                return render(request, 'users/upload.html', {"error": message})

            user = request.POST.get("user")
            image_file = request.FILES.get("image")

            if not user or not image_file:
                raise ValueError("Image and Title required")

            hashes = compute_hashes_from_file(image_file)

            is_duplicate, existing_block, duplicate_type = is_duplicate_image(hashes)

            if is_duplicate:
                message = (
                    "This exact image is already registered!"
                    if duplicate_type == "exact"
                    else "This image is visually similar to an existing registered image!"
                )

                return render(request, 'users/upload.html', {
                    "error": message,
                    "owner": existing_block["data"]["user"],
                    "timestamp": existing_block["timestamp"]
                })

            image_file.seek(0)

            upload_result = cloudinary.uploader.upload(
                image_file,
                folder="watermarked_images"
            )

            image_url = upload_result["secure_url"]

            block = add_block({
                "user": user,
                "hashes": hashes,
                "image_url": image_url
            })

            return render(request, 'users/upload.html', {
                "image_url": image_url,
                "owner": user,
                "timestamp": block["timestamp"],
                "sha256": hashes["sha256"]
            })

        except Exception as e:
            return render(request, 'users/upload.html', {"error": str(e)})

    return render(request, 'users/upload.html')


# =====================================================
# VERIFY PAGE (Now Shows Uploaded Image)
# =====================================================

@csrf_exempt
def extract_page(request):
    if request.method == "POST":
        try:
            image_file = request.FILES.get("image")
            if not image_file:
                raise ValueError("Please upload image")

            hashes = compute_hashes_from_file(image_file)

            image_file.seek(0)

            upload_result = cloudinary.uploader.upload(
                image_file,
                folder="verified_images"
            )

            uploaded_image_url = upload_result["secure_url"]

            result, block, similarity = verify_image(hashes)

            return render(request, 'users/extract.html', {
                "status": result,
                "uploaded_image_url": uploaded_image_url,
                "owner": block["data"]["user"] if block else None,
                "timestamp": block["timestamp"] if block else None,
                "similarity": similarity,
                "sha256": block["data"]["hashes"]["sha256"] if block else None,
                "phash": block["data"]["hashes"]["phash"] if block else None,
                "dhash": block["data"]["hashes"]["dhash"] if block else None
            })

        except Exception as e:
            return render(request, 'users/extract.html', {"error": str(e)})

    return render(request, 'users/extract.html')


# =====================================================
# VIEW BLOCKCHAIN
# =====================================================

def view_chain(request):
    chain = load_chain()
    is_valid, message = verify_blockchain()

    return render(request, 'users/chain.html', {
        "chain": chain,
        "is_valid": is_valid,
        "message": message
    })
