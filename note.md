2025.11.20

----

Installation Part

https://flask.palletsprojects.com/en/stable/installation/

Conda-venv init:

```
conda create -n Flask python=3.12
```

List installed packages in a conda environment:

```
conda list
```

Use pip to install Flask:

```
pip install Flask
```

----

Learn something about WSGI:

WSGI stands for Web Server Gateway Interface. 

It is a specification in Python (defined in PEP 333 and updated in PEP 3333) 

that describes how web servers communicate with Python web applications or frameworks. 

WSGI provides a standardized interface between web servers and Python web applications.

**how it works?**

- The server or “gateway” (such as Gunicorn, uWSGI, or mod_wsgi for Apache) receives HTTP requests.
    
- The application (like Django, Flask, Pyramid) is a Python callable (function or class with call).
    
- The server passes request information (environment variables) and a callback for starting the response to the application callable.
    
- The application processes this and returns the response, which the server sends back to the client.

**Conclusion**

So you can see WSGI makes out python project act as a web backend/server!

----

2025.11.21

----

## What is a Reverse Proxy?

A **reverse proxy** is a server (or service) that sits between internet clients (like browsers) and backend servers (like your Python WSGI server running Flask/Django). Instead of clients connecting directly to your WSGI server, all requests first go to the reverse proxy, which then forwards (proxies) them to the backend server. The reverse proxy also forwards responses back to the clients.

**Popular reverse proxies:**  
- Nginx  
- Apache (with mod_proxy)  
- Caddy  
- HAProxy  

---

## Typical Architecture

```
[Client] <---> [Reverse Proxy (Nginx/Apache)] <---> [WSGI Server (Gunicorn/uWSGI/Waitress)] <---> [Python App]
```

---

## Why Use a Reverse Proxy in Front of a WSGI Server?

1. **Security**
   - Hides your internal network structure.
   - Can block malicious requests or filter unwanted traffic.
   - Can terminate SSL/TLS (HTTPS), so your WSGI server only deals with HTTP.

2. **Scalability**
   - Distributes load to multiple backend servers (load balancing).
   - Makes it easy to add or remove servers behind the proxy.

3. **Performance**
   - Can serve static files (images, CSS, JS) directly—much faster than having Python do this.
   - Can cache requests and responses to reduce backend load.

4. **Reliability**
   - Handles failures gracefully (try another backend if one is down).
   - Can restart or update backend servers without affecting users.

5. **Routing/URL Management**
   - Can route different URLs to different backend services.
   - Allows for friendly URLs, rewriting, etc.

---

## Why Not Expose the WSGI Server Directly?

- WSGI servers (like Gunicorn) are focused on running your Python code, not on handling lots of concurrent internet users or managing SSL, security, etc.
- They are not as battle-tested as Nginx/Apache at dealing with malformed HTTP, DDoS attacks, slowloris attacks, etc.
- Exposing Gunicorn/uWSGI directly is more difficult to secure and scale.

---

## Example Flow

1. User visits `https://mywebsite.com/`.
2. Request reaches Nginx (reverse proxy), which:
   - Handles HTTPS.
   - Forwards request to Gunicorn on 127.0.0.1:8000.
3. Gunicorn processes request via your Flask/Django WSGI app.
4. Response goes back from Gunicorn to Nginx, then Nginx forwards to user.

---

## Summary Table

| Layer           | Handles...                             |
| --------------- | -------------------------------------- |
| Reverse Proxy   | SSL, routing, security, static assets  |
| WSGI Server     | Runs your Python web app (app logic)   |

---

**In conclusion:**  
A reverse proxy in front of a WSGI server is a standard, powerful pattern that combines the strengths of both: the resiliency, speed, and security toolset of Nginx/Apache, and the rich application logic of your Python web app.

---

**The nginx.conf**

```/opt/homebrew/etc/nginx/nginx.confs
server {
    listen 8080;  # 80 may require sudo, 8080 is easier for testing
    server_name localhost;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

----

Then start gunicorn on localhost:5000, now visit localhost:8080 can view my web app.

---

```
brew services start nginx # Start nginx
nginx -t -c /opt/homebrew/etc/nginx/nginx.conf # Reload conf file
nginx -s reload # Reload nginx
brew services stop nginx # Stop nginx
```

---

more WSGI servers:

Gunicorn, Waitress, mod_wsgi, uWSGI, gevent, eventlet, ASGI

| Server      | Features                                      | Advantages                               | Usage Conditions                                    | Disadvantages                                    |
|-------------|-----------------------------------------------|------------------------------------------|-----------------------------------------------------|--------------------------------------------------|
| **Gunicorn**| Pure-Python, pre-fork worker model, multi-worker| Easy setup, good performance, works with Flask, Django & WSGI apps, UNIX-friendly | Recommended for production WSGI apps on Linux/Mac, well-supported | Not natively supported on Windows, not async (out of the box) |
| **Waitress**| Pure-Python, multi-threaded, production-quality| Simple setup, cross-platform (Windows!), solid for Pyramid | Use for WSGI apps on Windows or cross-platform needs| No pre-fork (multi-thread), not as battle-tested at high scale |
| **mod_wsgi**| Apache module, integrates with Apache server   | Mature, benefits from Apache features, stable & secure | Deploying WSGI apps with Apache (enterprise/legacy) | Complicated setup, not standalone, Apache-only    |
| **uWSGI**   | Highly configurable, plugin-based, can serve WSGI/CGI/FastCGI apps, pre-fork | Very flexible, feature-rich, performant, supports Emperor mode | High-traffic, complex deployments needing advanced config| Steep learning curve, config complexity, less beginner-friendly |
| **gevent**  | Coroutine-based (greenlets), async networking | Excellent for async I/O, performant with many idle connections | Apps needing lots of concurrent sockets/connections, needs gevent-compatible WSGI apps | Not all Python code/libs are greenlet/async-safe, can break some code |
| **eventlet**| Coroutine-based (Green threads), async I/O    | Great for async networking, supports WSGI & WebSocket | Apps needing WebSockets or async tasks               | Compatibility issues with some libs, less maintained now |
| **ASGI**    | Spec (not a server itself!), async support    | Enables async Python (e.g. FastAPI, Starlette, Django Channels), supports HTTP/WS/websockets | Needed for async Python frameworks, use with servers like Daphne, Uvicorn, Hypercorn | Not for classic WSGI-only apps; use with modern async frameworks |

```
**Notes:**
- **WSGI** is the classic Python web server interface—for synchronous, classic web frameworks (Flask, Django, Pyramid…).
- **ASGI** is the newer interface for asynchronous frameworks (FastAPI, Starlette, Django Channels).
- **gevent** and **eventlet** can be used as WSGI servers but are fundamentally async/event-driven. Classic WSGI apps need to be modified/careful to run safely.
- **mod_wsgi** is tied to Apache, while others like Gunicorn/uWSGI/Waitress are standalone servers.
- **uWSGI** supports many “modes” and protocols beyond WSGI (more powerful, more complex).
- **Waitress** is one of the few fully supported on Windows.

---

Now start with the tutorial in the docs!

While using version control, ignore the following:

```
.gitignore

.venv/

*.pyc
__pycache__/

instance/

.pytest_cache/
.coverage
htmlcov/

dist/
build/
*.egg-info/
```

---

2025.11.22

---

The Test Coverage part will be delayed...


