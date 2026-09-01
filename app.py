# app.py
"""
THE HEART OF THE APPLICATION

WHAT IS FLASK?
- Micro web framework for Python
- "Micro" means minimal core - you add what you need
- Handles: routing, request/response, templates

HOW WEB REQUEST WORKS:
1. Browser: GET http://localhost:5000/aB3xY9
2. Flask receives request
3. Flask finds matching route (the @app.route decorator)
4. Flask calls the function
5. Function returns response
6. Browser receives response

HTTP METHODS:
- GET: retrieve data (browser navigation, clicking links)
- POST: send data (form submissions, creating resources)
- DELETE: remove data
- PUT/PATCH: update data
"""

from flask import Flask, request, jsonify, redirect, render_template, abort
from datetime import datetime
import logging

from config import config
from database import db, init_db
from models import URL
from utility import generate_short_code, validate_url


# ============================================================
# APPLICATION FACTORY PATTERN
# ============================================================
def create_app(config_name='default'):
    """
    Create and configure the Flask application
    
    WHY FACTORY PATTERN?
    - Easy to create different app instances (testing, production)
    - Avoids circular imports
    - More testable code
    
    EXAMPLE:
    app = create_app('development')  # Dev settings
    app = create_app('production')   # Prod settings
    test_app = create_app('testing') # Test settings
    """
    
    # Flask(__name__): create Flask app
    # __name__: tells Flask where to find templates and static files
    # If __name__ == 'app', Flask looks in 'app/templates/' and 'app/static/'
    app = Flask(__name__)
    
    # Load configuration from config dictionary
    # app.config.from_object(): load all class attributes as config
    app.config.from_object(config[config_name])
    
    # ============================================================
    # LOGGING SETUP
    # ============================================================
    """
    WHY LOGGING?
    - Track what's happening in your app
    - Debug issues in production (no print statements in prod!)
    - Audit trail: who accessed what, when
    
    LOG LEVELS (lowest to highest):
    DEBUG → INFO → WARNING → ERROR → CRITICAL
    """
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        # Output: 2024-01-15 10:30:00 - app - INFO - URL created: aB3xY9
    )
    logger = logging.getLogger(__name__)
    
    # Initialize database
    init_db(app)
    
    
    # ============================================================
    # ROUTE 1: HOME PAGE
    # ============================================================
    @app.route('/')
    def home():
        """
        Serve the main page
        
        HOW IT WORKS:
        - @app.route('/'): Register this function for URL '/'
        - When someone visits http://localhost:5000/
        - Flask calls this function
        - render_template: reads HTML file and returns it
        
        WHY render_template instead of return '<html>...'?
        - Separation of concerns: HTML in templates, logic in Python
        - Templates support variables, loops, conditions (Jinja2)
        - Easier to maintain
        """
        return render_template('index.html')
    
    
    # ============================================================
    # ROUTE 2: CREATE SHORT URL (POST /api/shorten)
    # ============================================================
    @app.route('/api/shorten', methods=['POST'])
    def shorten_url():
        """
        Accept a long URL and return a short URL
        
        REQUEST (what client sends):
        POST /api/shorten
        Content-Type: application/json
        {
            "url": "https://www.very-long-url.com/with/lots/of/path"
        }
        
        RESPONSE (what we send back):
        {
            "success": true,
            "short_url": "http://localhost:5000/aB3xY9",
            "short_code": "aB3xY9",
            "original_url": "https://www.very-long-url.com/with/lots/of/path"
        }
        
        FLOW:
        1. Get JSON data from request
        2. Validate the URL
        3. Check if URL already shortened (optional)
        4. Generate unique short code
        5. Save to database
        6. Return short URL
        """
        
        logger.info("📨 Received request to shorten URL")
        
        # ── Step 1: Get request data ──────────────────────────
        """
        request.get_json():
        - Reads the request body
        - Parses JSON text into Python dictionary
        - Returns None if body is not valid JSON
        
        WHY silent=True?
        - Without it: raises exception on invalid JSON
        - With it: returns None on invalid JSON (we handle it gracefully)
        """
        data = request.get_json(silent=True)
        
        # Check if request has a body
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body must be JSON',
                'hint': 'Send: {"url": "https://example.com"}'
            }), 400
            # 400 = Bad Request: client sent invalid data
        
        # Get the URL from request data
        # .get('url'): safely get 'url' key, returns None if missing
        # .strip(): remove whitespace from beginning/end
        original_url = data.get('url', '').strip()
        
        # Check if URL was provided
        if not original_url:
            return jsonify({
                'success': False,
                'error': 'URL is required',
                'hint': 'Send: {"url": "https://example.com"}'
            }), 400
        
        # ── Step 2: Validate URL ──────────────────────────────
        is_valid, message = validate_url(original_url)
        
        if not is_valid:
            return jsonify({
                'success': False,
                'error': f'Invalid URL: {message}'
            }), 400
        
        # ── Step 3: Check if URL already exists ──────────────
        """
        WHY CHECK FOR EXISTING?
        - Same URL → same short code (idempotent behavior)
        - Saves database space
        - User gets consistent short URL for same long URL
        
        .filter_by(): SQL WHERE clause
        .first(): get first result, or None if not found
        
        SQL equivalent: SELECT * FROM urls WHERE original_url = ? LIMIT 1
        """
        existing_url = URL.query.filter_by(original_url=original_url).first()
        
        if existing_url:
            logger.info(f"♻️  URL already exists: {existing_url.short_code}")
            return jsonify({
                'success': True,
                'message': 'URL already shortened',
                'data': existing_url.to_dict()
            }), 200
        
        # ── Step 4: Generate unique short code ───────────────
        """
        WHY LOOP?
        Random codes might collide (same code generated twice)
        We keep trying until we find a unique one
        
        Probability of collision with 62^6 = 56 billion combinations
        and 1 million URLs: about 0.9% - rare but possible!
        
        Max attempts: prevent infinite loop if somehow all codes taken
        """
        max_attempts = 10
        short_code = None
        
        for attempt in range(max_attempts):
            # Generate candidate code
            candidate_code = generate_short_code(length=6)
            
            # Check if this code already exists in database
            # SQL: SELECT COUNT(*) FROM urls WHERE short_code = ?
            existing_code = URL.query.filter_by(short_code=candidate_code).first()
            
            if not existing_code:
                # Found a unique code!
                short_code = candidate_code
                logger.info(f"✨ Generated unique code: {short_code} (attempt {attempt + 1})")
                break
        
        if not short_code:
            # Extremely rare - couldn't find unique code
            logger.error("❌ Failed to generate unique short code")
            return jsonify({
                'success': False,
                'error': 'Could not generate unique short code. Please try again.'
            }), 500
            # 500 = Internal Server Error: server-side problem
        
        # ── Step 5: Save to database ──────────────────────────
        """
        DATABASE TRANSACTION:
        1. Create URL object (Python object in memory)
        2. db.session.add(): stage the object (like git add)
        3. db.session.commit(): write to database (like git commit)
        
        WHY TRANSACTIONS?
        - Atomic: either ALL changes save or NONE do
        - If error occurs: rollback() undoes everything
        - Prevents partial/corrupt data
        
        Get client IP:
        request.remote_addr: IP of the client
        request.headers.get('X-Forwarded-For'): real IP behind proxy/load balancer
        """
        
        # Get client IP for tracking (optional)
        client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        
        # Create new URL record
        new_url = URL(
            original_url=original_url,
            short_code=short_code,
            created_by_ip=client_ip
        )
        
        try:
            db.session.add(new_url)    # Stage the insert
            db.session.commit()         # Execute: INSERT INTO urls ...
            
            logger.info(f"✅ URL saved: {short_code} -> {original_url[:50]}")
            
            # ── Step 6: Return response ───────────────────────
            """
            jsonify(): converts Python dict to JSON response
            Sets Content-Type: application/json header automatically
            
            HTTP Status 201 = Created
            (200 = OK, 201 = Created, difference matters for REST APIs)
            """
            return jsonify({
                'success': True,
                'message': 'Short URL created successfully',
                'data': new_url.to_dict()
            }), 201
            
        except Exception as e:
            # Something went wrong - undo all database changes
            db.session.rollback()
            logger.error(f"❌ Database error: {str(e)}")
            return jsonify({
                'success': False,
                'error': 'Failed to save URL to database'
            }), 500
    
    
    # ============================================================
    # ROUTE 3: REDIRECT SHORT URL
    # ============================================================
    @app.route('/<short_code>')
    def redirect_to_url(short_code):
        """
        The core feature! Redirect short URL to original URL
        
        HOW IT WORKS:
        1. User visits: http://localhost:5000/aB3xY9
        2. Flask captures 'aB3xY9' from URL path
        3. We look it up in database
        4. Return redirect response to original URL
        5. Browser automatically follows redirect
        
        URL VARIABLE:
        <short_code> in route captures that part of URL
        Flask passes it as function parameter
        
        Example:
        Route: /<short_code>
        URL:   /aB3xY9
        Result: short_code = 'aB3xY9'
        
        HTTP REDIRECTS:
        301 = Permanent Redirect (browser caches it)
        302 = Temporary Redirect (browser asks every time)
        
        WHY 302 for URL shorteners?
        - We might change where short code points
        - We need to count every click (302 ensures browser asks each time)
        - If we used 301, browser would skip our server after first visit!
        """
        
        logger.info(f"🔗 Redirect request for code: {short_code}")
        
        # Look up the short code in database
        # .get_or_404(): returns record OR automatically returns 404 response
        # SQL: SELECT * FROM urls WHERE short_code = ?
        url_record = URL.query.filter_by(short_code=short_code).first()
        
        if not url_record:
            logger.warning(f"⚠️  Short code not found: {short_code}")
            # Return 404 page
            return render_template('404.html', short_code=short_code), 404
        
        # Update analytics (click count + last accessed time)
        try:
            url_record.increment_clicks()
            db.session.commit()
            logger.info(f"📊 Click #{url_record.click_count} for {short_code}")
        except Exception as e:
            # Don't fail the redirect if analytics update fails
            # User should still get redirected even if we can't save stats
            db.session.rollback()
            logger.error(f"⚠️  Failed to update click count: {str(e)}")
        
        # Perform the redirect!
        # redirect(): returns HTTP 302 response with Location header
        # Browser sees: "302 Found, Location: https://original-url.com"
        # Browser then automatically navigates to that URL
        logger.info(f"↗️  Redirecting to: {url_record.original_url[:50]}")
        return redirect(url_record.original_url, code=302)
    
    
    # ============================================================
    # ROUTE 4: GET URL STATISTICS
    # ============================================================
    @app.route('/api/stats/<short_code>', methods=['GET'])
    def get_stats(short_code):
        """
        Get statistics for a short URL
        
        REQUEST: GET /api/stats/aB3xY9
        
        RESPONSE:
        {
            "success": true,
            "data": {
                "short_code": "aB3xY9",
                "original_url": "https://...",
                "click_count": 42,
                "created_at": "2024-01-15 10:30:00"
            }
        }
        """
        
        url_record = URL.query.filter_by(short_code=short_code).first()
        
        if not url_record:
            return jsonify({
                'success': False,
                'error': f'Short code "{short_code}" not found'
            }), 404
            # 404 = Not Found
        
        return jsonify({
            'success': True,
            'data': url_record.to_dict()
        }), 200
    
    
    # ============================================================
    # ROUTE 5: GET ALL URLs
    # ============================================================
    @app.route('/api/urls', methods=['GET'])
    def get_all_urls():
        """
        Get all shortened URLs (with pagination)
        
        WHAT IS PAGINATION?
        - Don't return ALL records at once (could be millions!)
        - Return small chunks: page 1 = records 1-10, page 2 = 11-20, etc.
        
        REQUEST: GET /api/urls?page=1&per_page=10
        
        URL PARAMETERS (query string):
        /api/urls?page=2&per_page=5
        page = 2, per_page = 5
        Returns records 6-10
        """
        
        # Get pagination parameters from URL query string
        # request.args: dictionary of URL parameters
        # int(...) or default: convert to int, use default if missing or invalid
        try:
            page = int(request.args.get('page', 1))
            per_page = int(request.args.get('per_page', 10))
        except ValueError:
            return jsonify({'success': False, 'error': 'Invalid page parameters'}), 400
        
        # Validate pagination params
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 10
        
        """
        SQLAlchemy Pagination:
        .order_by(URL.created_at.desc()): sort newest first
        .paginate(): split into pages
        
        SQL equivalent:
        SELECT * FROM urls ORDER BY created_at DESC LIMIT 10 OFFSET 0
        """
        pagination = URL.query.order_by(
            URL.created_at.desc()  # Newest first
        ).paginate(
            page=page,
            per_page=per_page,
            error_out=False  # Don't raise error if page out of range
        )
        
        return jsonify({
            'success': True,
            'data': {
                'urls': [url.to_dict() for url in pagination.items],
                # List comprehension: for each url in results, call .to_dict()
                
                'pagination': {
                    'current_page': page,
                    'per_page': per_page,
                    'total_pages': pagination.pages,
                    'total_urls': pagination.total,
                    'has_next': pagination.has_next,
                    'has_prev': pagination.has_prev
                }
            }
        }), 200
    
    
    # ============================================================
    # ROUTE 6: DELETE A SHORT URL
    # ============================================================
    @app.route('/api/urls/<short_code>', methods=['DELETE'])
    def delete_url(short_code):
        """
        Delete a short URL
        
        REQUEST: DELETE /api/urls/aB3xY9
        
        RESPONSE:
        {"success": true, "message": "URL deleted successfully"}
        """
        
        url_record = URL.query.filter_by(short_code=short_code).first()
        
        if not url_record:
            return jsonify({
                'success': False,
                'error': f'Short code "{short_code}" not found'
            }), 404
        
        try:
            db.session.delete(url_record)  # Stage the delete
            db.session.commit()             # Execute: DELETE FROM urls WHERE ...
            
            logger.info(f"🗑️  Deleted URL: {short_code}")
            
            return jsonify({
                'success': True,
                'message': f'Short URL "{short_code}" deleted successfully'
            }), 200
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"❌ Delete failed: {str(e)}")
            return jsonify({
                'success': False,
                'error': 'Failed to delete URL'
            }), 500
    
    
    # ============================================================
    # ERROR HANDLERS
    # ============================================================
    """
    WHY ERROR HANDLERS?
    - Default Flask errors return HTML pages
    - API clients expect JSON responses
    - Consistent error format across all endpoints
    - User-friendly error messages
    """
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found errors"""
        # Check if request expects JSON or HTML
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'error': 'Endpoint not found'}), 404
        return render_template('404.html'), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        """Handle 405 Method Not Allowed (e.g., GET request to POST-only endpoint)"""
        return jsonify({
            'success': False,
            'error': 'Method not allowed',
            'hint': 'Check if you are using the correct HTTP method (GET/POST/DELETE)'
        }), 405
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error"""
        db.session.rollback()  # Clean up any failed transactions
        return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    
    return app  # Return the configured app


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================
"""
WHY if __name__ == '__main__'?
- This code only runs when you execute: python app.py
- If another file imports app.py, this code does NOT run
- Prevents accidentally starting server when importing

__name__: 
- When running directly: __name__ == '__main__'
- When imported: __name__ == 'app' (filename)
"""

if __name__ == '__main__':
    # Create the application
    app = create_app('development')
    
    print("\n" + "="*50)
    print("🚀 URL Shortener Server Starting!")
    print("="*50)
    print("📍 Home:    http://localhost:5000")
    print("📍 API:     http://localhost:5000/api/shorten")
    print("📍 All URLs: http://localhost:5000/api/urls")
    print("="*50 + "\n")
    
    # Start the development server
    # debug=True: auto-restart on code changes, detailed error pages
    # host='0.0.0.0': accept connections from any IP (not just localhost)
    # port=5000: listen on port 5000
    app.run(debug=True, host='0.0.0.0', port=5000)