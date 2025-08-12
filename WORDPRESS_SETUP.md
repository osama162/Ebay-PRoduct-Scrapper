# WordPress/WooCommerce Setup Guide

## Step 1: Get Your WordPress Details

### 1.1 WordPress Site URL

- Go to your WordPress admin panel
- Copy your site URL from the address bar
- Example: `https://myshop.com` (no trailing slash)

### 1.2 Create Application Password (Recommended Method)

1. **Go to WordPress Admin** → **Users** → **Profile**
2. **Scroll down to "Application Passwords"**
3. **Click "Add New Application Password"**
4. **Enter a name** (e.g., "eBay Image Uploader")
5. **Click "Add New Application Password"**
6. **Copy the generated password** (it looks like: `abcd efgh ijkl mnop`)

⚠️ **Important**: Save this password immediately - you won't see it again!

### 1.3 Alternative: WooCommerce API Keys

If you prefer API keys:

1. **Go to WooCommerce** → **Settings** → **Advanced** → **REST API**
2. **Click "Add Key"**
3. **Set permissions** to "Read/Write"
4. **Copy the Consumer Key and Consumer Secret**

## Step 2: Configure the App

1. **Open `config.py`** in your project folder
2. **Replace the placeholder values** with your actual details:

```python
WORDPRESS_CONFIG = {
    "site_url": "https://yoursite.com",  # Your actual site URL
    "username": "admin",                 # Your WordPress username
    "application_password": "abcd efgh ijkl mnop",  # Your app password
    "search_by_name": True,
    "search_by_sku": True,
    "image_naming": "product_name",
    "main_image_index": 0,
    "gallery_images": [1, 2],
}
```

## Step 3: Test Connection

1. **Run your app**: `python app.py`
2. **Upload some images** from eBay
3. **Click "Upload to WordPress"** button
4. **Search for a product** to test the connection

## Troubleshooting

### "Connection Failed" Error

- Check your site URL (no trailing slash)
- Verify username and password
- Ensure REST API is enabled in WordPress

### "Permission Denied" Error

- Make sure your user has admin or editor permissions
- Check if WooCommerce REST API is enabled

### "Product Not Found" Error

- Verify the product exists in WooCommerce
- Check if you're searching by the right criteria (name/SKU)

## Security Notes

- ✅ **Application passwords are secure** - they can be revoked anytime
- ✅ **API keys are secure** - they have limited permissions
- ❌ **Never use your main login password**
- ❌ **Don't share your config file** (add it to .gitignore)

## Need Help?

If you encounter issues:

1. Check WordPress error logs
2. Verify REST API is working: visit `yoursite.com/wp-json/`
3. Test WooCommerce API: visit `yoursite.com/wp-json/wc/v3/`
