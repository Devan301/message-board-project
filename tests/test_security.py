import pytest
from app import create_app, db

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_security_headers(client):
    """OWASP A05 — security headers must be present on every response"""
    r = client.get('/login')
    assert 'X-Content-Type-Options' in r.headers
    assert 'X-Frame-Options' in r.headers

def test_no_sql_injection_login(client):
    """OWASP A03 — SQL injection attempt must not bypass authentication"""
    r = client.post('/login', data={
        'username': "' OR '1'='1",
        'password': 'anything'
    })
    # Must not be redirected to index (auth bypass would mean status 302 to /)
    assert b'Invalid' in r.data or r.status_code == 200

def test_register_length_limit(client):
    """Input validation — usernames over 32 chars must be rejected"""
    r = client.post('/register', data={
        'username': 'a' * 200,
        'email': 'x@x.com',
        'password': 'password123',
        'confirm': 'password123'
    })
    assert r.status_code == 200  # form rejected, not saved

def test_unauthenticated_redirect(client):
    """OWASP A01 — unauthenticated access to protected routes must redirect to login"""
    r = client.get('/')
    assert r.status_code == 302
    assert '/login' in r.location

def test_xss_content_not_executed(client):
    """OWASP A03 — XSS payload stored as plain text, not rendered as HTML"""
    from app.models import User, Post
    from app import db
    with client.application.app_context():
        user = User(username='testuser', email='t@t.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        post = Post(content='<script>alert(1)</script>', user_id=user.id)
        db.session.add(post)
        db.session.commit()
    # Log in
    client.post('/login', data={'username': 'testuser', 'password': 'password123'})
    r = client.get('/')
    # Script tag must be escaped, not present as raw HTML
    assert b'<script>alert(1)</script>' not in r.data
    assert b'&lt;script&gt;' in r.data

def test_password_not_stored_plain(client):
    """OWASP A02 — passwords must be hashed, never stored in plain text"""
    from app.models import User
    from app import db
    with client.application.app_context():
        user = User(username='hashtest', email='h@h.com')
        user.set_password('mysecretpassword')
        db.session.add(user)
        db.session.commit()
        saved = User.query.filter_by(username='hashtest').first()
        assert saved.password_hash != 'mysecretpassword'
        assert len(saved.password_hash) > 20
