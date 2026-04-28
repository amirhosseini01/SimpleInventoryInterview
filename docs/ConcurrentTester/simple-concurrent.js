// Simple concurrent request tester
// Usage: node simple-concurrent.js

const numberOfRequests = 100; // Change this to desired number
const productId = 1;
const quantity = 10;

async function sendRequest() {
    const response = await fetch('http://localhost:8000/api/adjust-stock/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: quantity,
            movement_type: "OUT"
        })
    });

    const data = await response.json();
    return { status: response.status, data };
}

async function runConcurrentTest() {
    console.log(`Sending ${numberOfRequests} concurrent requests...\n`);

    const startTime = performance.now();

    // Create array of promises
    const promises = Array(numberOfRequests).fill().map(() =>
        sendRequest().catch(error => ({ error: error.message }))
    );

    // Execute all simultaneously
    const results = await Promise.all(promises);

    const endTime = performance.now();
    const totalTime = ((endTime - startTime) / 1000).toFixed(2);

    // Display results
    results.forEach((result, index) => {
        if (result.error) {
            console.log(`Request ${index + 1}: ❌ Error - ${result.error}`);
        } else {
            console.log(`Request ${index + 1}: ${result.status} - ${JSON.stringify(result.data)}`);
        }
    });

    console.log(`\n✅ Completed ${numberOfRequests} requests in ${totalTime} seconds`);
}

runConcurrentTest();