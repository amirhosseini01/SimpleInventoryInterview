const axios = require('axios');
// If using Node.js 18+, you can use native fetch instead

class StockConcurrentTester {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
        this.endpoint = '/api/adjust-stock/';
    }

    // Single request function
    async decreaseStock(productId, quantity) {
        try {
            const response = await axios.post(`${this.baseURL}${this.endpoint}`, {
                product_id: productId,
                quantity: quantity,
                movement_type: "OUT"
            }, {
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            return {
                success: true,
                data: response.data,
                status: response.status
            };
        } catch (error) {
            return {
                success: false,
                error: error.response ? error.response.data : error.message,
                status: error.response ? error.response.status : 500
            };
        }
    }

    // Send concurrent requests
    async sendConcurrentRequests(productId, quantity, concurrentCount = 10) {
        console.log(`\n🚀 Starting concurrent test`);
        console.log(`📦 Product ID: ${productId}`);
        console.log(`📉 Quantity per request: ${quantity}`);
        console.log(`🔢 Number of concurrent requests: ${concurrentCount}`);
        console.log(`📍 Endpoint: ${this.baseURL}${this.endpoint}\n`);

        const startTime = Date.now();

        // Create array of promises
        const promises = Array(concurrentCount).fill().map((_, index) => {
            return this.decreaseStock(productId, quantity)
                .then(result => ({
                    ...result,
                    requestIndex: index + 1
                }));
        });

        // Execute all requests concurrently
        const results = await Promise.all(promises);

        const endTime = Date.now();
        const totalTime = (endTime - startTime) / 1000;

        // Analyze results
        this.analyzeResults(results, totalTime);

        return results;
    }

    // Send requests with delay between batches
    async sendBatchRequests(productId, quantity, batchSize = 5, totalRequests = 20) {
        console.log(`\n🚀 Starting batch concurrent test`);
        console.log(`📦 Product ID: ${productId}`);
        console.log(`📉 Quantity per request: ${quantity}`);
        console.log(`📦 Batch size: ${batchSize}`);
        console.log(`📊 Total requests: ${totalRequests}`);
        console.log(`📍 Endpoint: ${this.baseURL}${this.endpoint}\n`);

        const allResults = [];
        const batches = Math.ceil(totalRequests / batchSize);

        for (let batch = 0; batch < batches; batch++) {
            const startIndex = batch * batchSize;
            const currentBatchSize = Math.min(batchSize, totalRequests - startIndex);

            console.log(`📨 Sending batch ${batch + 1}/${batches} (${currentBatchSize} requests)`);

            const promises = Array(currentBatchSize).fill().map((_, index) => {
                return this.decreaseStock(productId, quantity)
                    .then(result => ({
                        ...result,
                        batchNumber: batch + 1,
                        requestIndex: startIndex + index + 1
                    }));
            });

            const batchResults = await Promise.all(promises);
            allResults.push(...batchResults);

            // Small delay between batches
            if (batch < batches - 1) {
                await this.sleep(1000);
            }
        }

        this.analyzeResults(allResults, null);
        return allResults;
    }

    // Analyze and display results
    analyzeResults(results, totalTime) {
        const successResults = results.filter(r => r.success);
        const failedResults = results.filter(r => !r.success);

        console.log('\n📊 RESULTS SUMMARY');
        console.log('═══════════════════════════════════');
        console.log(`✅ Successful: ${successResults.length}/${results.length}`);
        console.log(`❌ Failed: ${failedResults.length}/${results.length}`);

        if (totalTime) {
            console.log(`⏱️  Total time: ${totalTime.toFixed(2)} seconds`);
            console.log(`⚡ Requests per second: ${(results.length / totalTime).toFixed(2)}`);
        }

        // Show detailed results
        console.log('\n📋 DETAILED RESULTS:');
        console.log('───────────────────────────────────');

        results.forEach((result, index) => {
            const status = result.success ? '✅' : '❌';
            const requestInfo = result.requestIndex ? `Request #${result.requestIndex}` : `Request #${index + 1}`;

            console.log(`${status} ${requestInfo}: Status ${result.status}`);

            if (result.success && result.data) {
                console.log(`   Response: ${JSON.stringify(result.data)}`);
            }

            if (!result.success) {
                console.log(`   Error: ${JSON.stringify(result.error)}`);
            }
        });

        // Show response distribution for successful requests
        if (successResults.length > 0) {
            console.log('\n📈 RESPONSE DISTRIBUTION (Successful):');
            console.log('───────────────────────────────────');
            const statusCodes = {};
            successResults.forEach(r => {
                statusCodes[r.status] = (statusCodes[r.status] || 0) + 1;
            });
            Object.entries(statusCodes).forEach(([code, count]) => {
                console.log(`   HTTP ${code}: ${count} requests`);
            });
        }
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Main execution
async function main() {
    const tester = new StockConcurrentTester('http://localhost:8000');

    // Configuration
    const config = {
        productId: 1,
        quantity: 10,
        concurrentRequests: 10,  // Number of simultaneous requests
        runBatchTest: false,     // Set to true to run batch test instead
        batchSize: 5,
        totalRequests: 20
    };

    // Parse command line arguments
    const args = process.argv.slice(2);
    args.forEach(arg => {
        if (arg.startsWith('--product=')) config.productId = parseInt(arg.split('=')[1]);
        if (arg.startsWith('--quantity=')) config.quantity = parseInt(arg.split('=')[1]);
        if (arg.startsWith('--concurrent=')) config.concurrentRequests = parseInt(arg.split('=')[1]);
        if (arg === '--batch') config.runBatchTest = true;
    });

    console.log('🎯 STOCK DECREASE CONCURRENT TESTER');
    console.log('═══════════════════════════════════');
    console.log(`Product ID: ${config.productId}`);
    console.log(`Quantity: ${config.quantity}`);
    console.log('═══════════════════════════════════\n');

    try {
        if (config.runBatchTest) {
            await tester.sendBatchRequests(
                config.productId,
                config.quantity,
                config.batchSize,
                config.totalRequests
            );
        } else {
            await tester.sendConcurrentRequests(
                config.productId,
                config.quantity,
                config.concurrentRequests
            );
        }

        console.log('\n✨ Test completed successfully!');
    } catch (error) {
        console.error('\n❌ Test failed:', error.message);
    }
}

// Run the script
if (require.main === module) {
    main();
}

module.exports = StockConcurrentTester;