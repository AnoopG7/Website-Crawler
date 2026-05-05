# 📚 API Documentation Guide

## FastAPI-Style Interactive Documentation

Your Web Search Engine now has a **beautiful interactive API documentation page** similar to FastAPI's Swagger UI!

---

## How to Access

### Step 1: Start the Server
```bash
cd /Users/anoop/VSC/Sem-4/SystemDesign/WebSearchEngine
./venv/bin/python -m src.api.app
```

Expected output:
```
 * Running on http://127.0.0.1:8080
```

### Step 2: Open Documentation in Browser
```
http://127.0.0.1:8080/docs
```

---

## Features of the Documentation Page

### 🎨 Beautiful Design
- **Gradient header** with project name
- **Collapsible endpoint sections** - click to expand/collapse
- **Color-coded HTTP methods**:
  - GET endpoints: Blue (#61affe)
  - POST endpoints: Green (#49cc90)

### 🧪 Interactive Testing
Each endpoint has a **"Try it out"** section where you can:
1. Enter parameters/body
2. Click **"Send Request"**
3. See live response below

### 📋 Pre-filled Examples
- Every endpoint shows example requests and responses
- Syntax-highlighted JSON (dark theme)
- Real response format from your API

---

## Endpoints Available to Test

| Endpoint | Method | What You Can Test |
|-----------|--------|-------------------|
| `/search` | GET | Search with keywords, pagination |
| `/crawl` | POST | Submit URLs to crawl |
| `/suggest` | GET | Get autocomplete suggestions |
| `/status` | GET | Check system statistics |
| `/recrawl` | POST | Re-crawl stale pages |

---

## Step-by-Step Testing Guide

### 1. Test GET /search
1. Open http://127.0.0.1:8080/docs
2. Click on the **GET /search** section to expand
3. Scroll to **"Try it out"**
4. Enter `example` in the "Query" field
5. Click **"Send Request"**
6. See live response with results!

**Expected**: Returns JSON with search results

---

### 2. Test POST /crawl
1. Expand **POST /crawl** section
2. Scroll to **"Try it out"**
3. Enter in the JSON body:
```json
{
  "urls": [
    "https://example.com",
    "https://www.httpbin.org"
  ]
}
```
4. Click **"Send Request"**
5. See response showing pages crawled

**Expected**: `{"status": "completed", "pages_crawled": 2, ...}`

---

### 3. Test GET /suggest
1. Expand **GET /suggest** section
2. Enter `exa` in the "Query" field
3. Click **"Send Request"**

**Expected**: `{"query": "exa", "suggestions": ["example", "examples"]}`

---

### 4. Test GET /status
1. Expand **GET /status** section
2. Click **"Send Request"**

**Expected**: `{"total_documents": 2, "total_terms": 117, ...}`

---

## Comparison to FastAPI

| Feature | FastAPI Swagger | Our Flask Docs |
|---------|------------------|----------------|
| Interactive testing | ✅ | ✅ |
| Syntax highlighting | ✅ | ✅ |
| Collapsible sections | ✅ | ✅ |
| Try-it-out buttons | ✅ | ✅ |
| Live response | ✅ | ✅ |
| Auto-generated from code | ✅ | Manual (but same UI) |

---

## Screenshots Description

### Header Section
```
┌─────────────────────────────────────────────────┐
│  🔍 Web Search Engine API                    │
│  Interactive API documentation - Test endpoints │
└─────────────────────────────────────────────────┘
(Gradient: purple-to-pink)
```

### Endpoint Section
```
┌─────────────────────────────────────────────────┐
│ [GET] /search  📌 Search for keywords       │
└─────────────────────────────────────────────────┘
(click to expand)
    Parameters: q (string, required)
    Try it out: [example    ] [Send Request]
    Response: { "query": "example", "results": [...] }
```

---

## Customization

Want to change the documentation? Edit:
```
docs/api_documentation.html
```

**Easy changes**:
- Change colors: Edit CSS variables in `<style>` tag
- Add new endpoints: Copy an endpoint block and modify
- Change header text: Edit the `<div class="header">` section

---

## Troubleshooting

### Issue: "Cannot access /docs"
**Solution**: Make sure server is running:
```bash
./venv/bin/python -m src.api.app
```

### Issue: "Page not found"
**Solution**: Use correct URL:
```
http://127.0.0.1:8080/docs
(Note: /docs NOT /documentation)
```

### Issue: "Try it out" buttons not working
**Solution**: Make sure you're accessing via `127.0.0.1:8080`, not file://

---

## Why This is Awesome 🎉

1. **No external dependencies** - Pure HTML/CSS/JS
2. **Self-contained** - Single HTML file
3. **Professional look** - Matches FastAPI quality
4. **Easy testing** - No Postman/curl needed
5. **Great for demos** - Impress your professors!
6. **Student-friendly** - No complex setup

---

## For Your Submission 📋

Include in your presentation:
1. **Screenshot of /docs page** (shows professionalism)
2. **Live demo** - Open /docs and test /search live
3. **Mention**: "Interactive API docs like FastAPI" 

**Git commit includes**:
```
a5ddcb5 feat: add interactive API documentation page (FastAPI-style)
```

**File location**: `docs/api_documentation.html` (379 lines of awesome!)

---

## Quick Reference

| URL | What It Does |
|-----|-------------|
| `http://127.0.0.1:8080/` | Flask default (404) |
| `http://127.0.0.1:8080/docs` | ✅ Interactive API Documentation |
| `http://127.0.0.1:8080/search?q=example` | Search API |
| `http://127.0.0.1:8080/status` | Status API |

---

**Enjoy your professional API documentation! 🚀**
