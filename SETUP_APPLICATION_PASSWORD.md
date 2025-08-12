# Quick Setup: Get WordPress Application Password

## Step 1: Go to WordPress Admin

1. Open your browser and go to: `https://memorabilia-store.co.uk/wp-admin`
2. Login with your admin credentials

## Step 2: Create Application Password

1. **Click on your username** in the top-right corner
2. **Click "Profile"** from the dropdown menu
3. **Scroll down** to the "Application Passwords" section
4. **Enter a name**: `eBay Image Uploader`
5. **Click "Add New Application Password"**
6. **Copy the generated password** (it looks like: `abcd efgh ijkl mnop`)

## Step 3: Update Config File

1. **Open `config.py`** in your project folder
2. **Replace** `"your_application_password_here"` with your actual password
3. **Save the file**

## Step 4: Test the App

1. **Restart your Flask app** (Ctrl+C, then `python app.py`)
2. **Try uploading images** to WordPress again

## Why This Fixes the Error:

- **WooCommerce API keys** only have access to WooCommerce data
- **Application passwords** give full WordPress permissions including media uploads
- **This method** allows you to upload images AND update products

## Example Config:

```python
WORDPRESS_CONFIG = {
    "site_url": "https://memorabilia-store.co.uk",
    "username": "admin",
    "application_password": "abcd efgh ijkl mnop",  # Your actual password here
    # ... rest of config
}
```

**⚠️ Important**: Save the password immediately - you won't see it again!
