#!/bin/bash
# Quick backend verification script
# Tests if backend is running and responding

echo "=== Career Intelligence - Backend Verification ==="
echo ""

# Check if backend is reachable
echo "1. Testing health endpoint..."
curl -s http://localhost:8000/health && echo "✓ Backend is healthy" || echo "✗ Backend not responding"

echo ""
echo "2. Testing root endpoint..."
curl -s http://localhost:8000/ && echo "✓ Root endpoint OK" || echo "✗ Root endpoint failed"

echo ""
echo "3. Testing Swagger UI..."
curl -s -I http://localhost:8000/api/docs | grep -q "200" && echo "✓ Swagger UI available" || echo "✗ Swagger UI not available"

echo ""
echo "4. Testing API endpoint..."
curl -s http://localhost:8000/api/jobs | grep -q "total\|error" && echo "✓ API responding" || echo "✗ API not responding"

echo ""
echo "=== Verification Complete ==="
