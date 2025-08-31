/**
 * Basic frontend tests for the MailCourier application
 * These tests verify that the main pages load correctly
 */

// Test configuration
const BASE_URL = 'http://localhost:3002';
const API_BASE_URL = 'http://localhost:8000';

// Simple Node.js test runner
const http = require('http');
const https = require('https');

function makeRequest(url) {
  return new Promise((resolve, reject) => {
    const protocol = url.startsWith('https') ? https : http;
    const req = protocol.get(url, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        resolve({
          statusCode: res.statusCode,
          headers: res.headers,
          body: data
        });
      });
    });
    req.on('error', reject);
    req.setTimeout(5000, () => {
      req.destroy();
      reject(new Error('Request timeout'));
    });
  });
}

async function runTests() {
  console.log('🚀 Starting basic frontend tests...');
  let passed = 0;
  let failed = 0;

  // Test 1: Check if frontend server is running
  try {
    const response = await makeRequest(BASE_URL);
    if (response.statusCode === 200 || response.statusCode === 302 || response.statusCode === 307) {
      console.log('✅ Frontend server is running');
      passed++;
    } else {
      console.log(`❌ Frontend server returned status: ${response.statusCode}`);
      failed++;
    }
  } catch (error) {
    console.log(`❌ Frontend server is not accessible: ${error.message}`);
    failed++;
  }

  // Test 2: Check if backend API is running
  try {
    const response = await makeRequest(`${API_BASE_URL}/health`);
    if (response.statusCode === 200) {
      console.log('✅ Backend API is running');
      passed++;
    } else {
      console.log(`❌ Backend API returned status: ${response.statusCode}`);
      failed++;
    }
  } catch (error) {
    console.log(`❌ Backend API is not accessible: ${error.message}`);
    failed++;
  }

  // Test 3: Check login page accessibility
  try {
    const response = await makeRequest(`${BASE_URL}/login`);
    if (response.statusCode === 200) {
      console.log('✅ Login page is accessible');
      passed++;
    } else {
      console.log(`❌ Login page returned status: ${response.statusCode}`);
      failed++;
    }
  } catch (error) {
    console.log(`❌ Login page is not accessible: ${error.message}`);
    failed++;
  }

  // Test 4: Check dashboard redirect (should redirect to login)
  try {
    const response = await makeRequest(`${BASE_URL}/`);
    if (response.statusCode === 302 || response.statusCode === 200 || response.statusCode === 307) {
      console.log('✅ Dashboard page responds correctly');
      passed++;
    } else {
      console.log(`❌ Dashboard page returned status: ${response.statusCode}`);
      failed++;
    }
  } catch (error) {
    console.log(`❌ Dashboard page is not accessible: ${error.message}`);
    failed++;
  }

  console.log('\n📊 Test Results:');
  console.log(`✅ Passed: ${passed}`);
  console.log(`❌ Failed: ${failed}`);
  console.log(`📈 Success Rate: ${((passed / (passed + failed)) * 100).toFixed(1)}%`);

  if (failed > 0) {
    process.exit(1);
  }
}

// Run tests
runTests().catch(error => {
  console.error('❌ Test runner failed:', error);
  process.exit(1);
});