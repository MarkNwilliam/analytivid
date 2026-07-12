"""
CLI interface for RAG system - called by MCP server.
Reads JSON from stdin, performs RAG operation, returns JSON result.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from rag_system import index_file, index_directory, query_rag, index_status, clear_index

def main():
    raw = sys.stdin.read()
    args = json.loads(raw)
    action = args.get("action")

    if action == "rag_index_file":
        path = args.get("path", "")
        chunks = index_file(path)
        print(json.dumps({"success": True, "chunks_indexed": chunks, "file": path}))

    elif action == "rag_index_directory":
        path = args.get("path", "")
        pattern = args.get("pattern", "**/*")
        result = index_directory(path, pattern)
        print(json.dumps({"success": True, **result}))

    elif action == "rag_query":
        query = args.get("query", "")
        n = args.get("n_results", 5)
        results = query_rag(query, n)
        print(json.dumps({"success": True, "results": results, "count": len(results)}))

    elif action == "rag_status":
        status = index_status()
        print(json.dumps({"success": True, **status}))

    elif action == "rag_clear":
        clear_index()
        print(json.dumps({"success": True, "message": "Index cleared"}))

    else:
        print(json.dumps({"success": False, "error": f"Unknown action: {action}"}))

if __name__ == "__main__":
    main()
