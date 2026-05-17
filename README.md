# Unique Image Identification and Ownership Monitoring Using Blockchain

A secure Django-based platform for uniquely identifying and verifying image ownership using blockchain technology, perceptual hashing, and Cloudinary storage.

## Features

- **User Registration & Authentication**
  - Secure user registration with validation
  - Login/logout functionality
  - Admin panel for user management

- **Image Upload & Blockchain Security**
  - Upload PNG images to secure in blockchain
  - Automatic hash computation (SHA256, pHash, dHash)
  - Duplicate/similarity detection
  - Immutable ownership records

- **Image Verification**
  - Extract and verify image ownership
  - Detect exact matches and similar images
  - Similarity percentage calculation

- **Blockchain Ledger**
  - View all registered images
  - Verify blockchain integrity
  - Transparent ownership history

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: SQLite3
- **Cloud Storage**: Cloudinary
- **Image Processing**: Pillow, imagehash
- **Frontend**: Tailwind CSS, Three.js
- **Blockchain**: Custom Python implementation

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd unique_image_identification_and_ownership_monitoring_using_blockchain
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Create a `.env` file in the project root:
   ```env
   DJANGO_SECRET_KEY=your-secret-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   
   # Cloudinary Configuration
   CLOUDINARY_CLOUD_NAME=your-cloud-name
   CLOUDINARY_API_KEY=your-api-key
   CLOUDINARY_API_SECRET=your-api-secret
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main site: http://127.0.0.1:8000
   - Admin panel: http://127.0.0.1:8000/admin

## Default Admin Credentials

- **Login ID**: admin
- **Password**: admin

## Project Structure

```
├── admins/                 # Admin app for user management
├── users/                  # Main user app
│   ├── views.py           # Core business logic
│   ├── models.py          # Database models
│   ├── forms.py           # Form definitions
│   └── blockchain.json    # Blockchain ledger
├── templates/             # HTML templates
│   ├── users/            # User dashboard templates
│   └── admins/           # Admin templates
├── static/               # Static files (CSS, JS, images)
├── media/               # Uploaded files
├── manage.py           # Django management script
├── settings.py         # Django settings
└── urls.py             # URL routing
```

## Usage Flow

1. **Register** as a new user
2. **Login** to access the dashboard
3. **Upload** an image to secure it in the blockchain
4. **Verify** image ownership using the Extract page
5. **View** the blockchain ledger for all registered images

## Hashing Details

The system uses three types of hashes:
- **SHA256**: Exact file hash for duplicate detection
- **pHash**: Perceptual hash for visual similarity
- **dHash**: Difference hash for image comparison

## License

