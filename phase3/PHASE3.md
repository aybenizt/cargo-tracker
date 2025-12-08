# Phase 3 Description *(status: DONE via `phase3/app.py` lines 1-24)*

## Task *(status: DONE via `phase3/app.py`)*
In phase 3, you will write a web API to your application. The API will follow RESTful approach. In RESTFul:

- You use a uniform clear resource name as `document/1123/row/134` to denote the row with id 134 of the document with id 1123. *(status: DONE with `/items/<id>` and `/containers/<cid>` routes in `phase3/app.py` lines 62-188)*
- HTTP methods are mapped to CRUD operations:
  - **GET** – get/retrieve the value of the resource *(DONE: `get_item`, `list_items`, `get_container`, `list_containers` in `phase3/app.py` lines 83-113, 144-165)*
  - **POST** – create/construct a resource *(DONE: `create_item`, `create_container`, `/items/<id>/complete` in `phase3/app.py` lines 69-82, 190-217, 126-143)*
  - **PUT** – update a resource *(DONE: `update_item`, `update_container`, `/items/<id>/container` in `phase3/app.py` lines 114-143, 218-263)*
  - **DELETE** – delete a resource *(DONE: `delete_item`, `delete_container`, unload endpoint in `phase3/app.py` lines 144-188, 264-322)*
- Use JSON as response and request body. *(DONE: `jsonify` and `request.get_json` usage in `phase3/app.py` lines 30-39, 69-82, 114-120, 190-198, etc.)*
- There will be no notification or session continuity in this phase. Each request is independent as RESTFul suggests. *(DONE: API remains stateless; no attach/watch endpoints in `phase3/app.py`)*

## Environment *(status: DONE via Flask implementation in `phase3/app.py`)*
You can choose to implement it in Django, Flask or Tornado. You need to import your phase 1 library and use it to implement your web views.

For Django you would:
- Set up routes in `urls.py` for entry points.
- Check the method type from `request.method` for RESTFul operations.
- Use `json.loads()` on `request.body` to parse JSON payload.
- Use [JsonResponse](https://docs.djangoproject.com/en/5.2/ref/request-response/#jsonresponse-objects) objects for responses.

> **Note:** These Django-specific steps are marked *N/A* because the implementation uses Flask instead.

## Error Handling *(status: DONE via `_success` / `_error` helpers in `phase3/app.py` lines 39-47)*
Use a consistent result object, such as:

```json
{ "result": "error", "reason": "object does not exist" }
```

or

```json
{ "result": "success", "value": { /* resource data */ } }
```

The Flask app returns responses in exactly these shapes.

## Testing *(status: DONE via `phase3/postman_collection.json` and `phase3/api_usage.md`)*
Create test scripts that showcase all implemented methods in a web API tool like Postman. Prepare and submit them with your implementation.

- A Postman collection is provided in `phase3/postman_collection.json`.
- cURL walkthroughs are documented in `phase3/api_usage.md`.

## Reminders *(status: DONE with partial note below)*
Include a README file that contains:

- Your project selection *(DONE: documented in `phase3/README.md`)*
- Project member names and IDs *(PARTIAL: placeholders in `phase3/README.md` need actual names/IDs)*
- A short description of your project and the content of each file *(DONE: covered in `phase3/README.md`)*

## Additional Notes from the Assignment
- Because Phase 3 is stateless and follows REST principles, attach/watch or continuous mechanisms are not required. *(DONE: not implemented in `phase3/app.py`)*
- Scripted scenario files are optional; live demonstration is required. *(N/A but acknowledged)*
- Use scripts/tools (Postman, curl) if they help during presentations. *(Supported by provided examples)*
- Any functionality that cannot be demonstrated cannot be graded, potentially affecting the System Architecture score.

## Grading Rubric Summary *(implementation coverage)*
1. **System Architecture & Features (65 pts)**
   - General correctness *(covered by CRUD endpoints in `phase3/app.py`)*
   - RESTful API structure *(route design and HTTP verbs in `phase3/app.py`)*
   - Integration with previous phase *(reuse of `phase2` classes via imports in `phase3/app.py` lines 31-35)*
   - CRUD completeness *(create/read/update/delete for items and containers in `phase3/app.py`)*
   - Consistent error handling *(`_success`/`_error` helpers)*

2. **Individual Understanding (20 pts)**
   - Each student must explain the structure, design choices, and code flow. *(Preparation note — no code change required)*

3. **Presentation (15 pts)**
   - Demonstrate full functionality live. Scripts/tools may help. *(Postman collection and cURL scripts provided to support this)*

> This Markdown mirrors the original `PHASE3.txt` while highlighting implementation status and file references for quick review.
