const http = require('http');

const data = JSON.stringify({
  model: "ag/gemini-3-flash",
  messages: [{ role: "user", content: "Apa itu wakalah dalam muamalah?" }],
  stream: true,
  temperature: 0.3
});

const options = {
  hostname: 'localhost',
  port: 8000,
  path: '/v1/chat/completions',
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Content-Length': data.length
  }
};

const req = http.request(options, (res) => {
  console.log(`STATUS: ${res.statusCode}`);
  res.on('data', (chunk) => {
    console.log(`BODY: ${chunk}`);
  });
  res.on('end', () => {
    console.log('No more data in response.');
  });
});

req.on('error', (e) => {
  console.error(`problem with request: ${e.message}`);
});

req.write(data);
req.end();
