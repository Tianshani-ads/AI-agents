# API Test Cases: Interactive Agentic Flow

This guide provides `curl` commands to test the human-in-the-loop workflow.

## 1. Start a New Flow
This initiates the agentic process. It will automatically stop after the first step (`resource_scrapper`) and wait for your review.

**Request:**
```bash
curl -X POST http://localhost:3001/api/v1/agent/run_flow \
     -H "Content-Type: application/json" \
     -d '{
           "url": "https://www.facebook.com/McDonalds",
           "description": "Post about new Happy Meal",
           "thread_id": "test-session-001"
         }'
```

**Expected Response:**
```json
{
  "status": "waiting_for_review",
  "thread_id": "test-session-001",
  "flow_results": {
    "last_node": "resource_scrapper",
    "scraped_data": { ... }
  }
}
```

---

## 2. Approve Step (Continue Flow)
If you are satisfied with the output of the last node, tell the agent to proceed to the next node.

**Request:**
```bash
curl -X POST http://localhost:3001/api/v1/agent/resume_flow \
     -H "Content-Type: application/json" \
     -d '{
           "thread_id": "test-session-001",
           "approved": true
         }'
```

**Expected Response:** The flow continues to the next node (`analyzer_agent`) and then pauses again.

---

## 3. Reject Step (Repeat with Feedback)
If you want the agent to change something, set `approved` to `false` and provide `feedback`. This will cause the agent to **repeat the last node** with your feedback.

**Request:**
```bash
curl -X POST http://localhost:3001/api/v1/agent/resume_flow \
     -H "Content-Type: application/json" \
     -d '{
           "thread_id": "test-session-001",
           "approved": false,
           "feedback": "The analysis is too brief. Please focus more on visuals."
         }'
```

**Expected Response:** The agent repeats the last node (e.g., `analyzer_agent`) and pauses again with a revised result.

---

## 4. Final Success
When all nodes are complete and approved, the final response will show `"status": "success"`.

**Expected Response:**
```json
{
  "status": "success",
  "thread_id": "test-session-001",
  "flow_results": {
    "last_node": "post",
    "post_result": { "status": "posted", ... }
  }
}
```
