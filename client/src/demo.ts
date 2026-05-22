/**
 * Reference TypeScript client for the Clinical MCP Server.
 *
 * Spawns the Python server as a stdio subprocess, lists its tools,
 * and invokes each one with a sample input.
 *
 * Run with: npm run demo
 */

import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

async function main(): Promise<void> {
    console.log('Spawning clinical-mcp-server over stdio...\n');

    // The server is installed via `pip install -e .` in the parent directory
    // and exposes the `clinical-mcp-server` CLI binary
    const transport = new StdioClientTransport({
        command: 'clinical-mcp-server',
    });

    const client = new Client(
        {
            name: 'clinical-mcp-client-demo',
            version: '0.1.0',
        },
        {
            capabilities: {},
        }
    );

    await client.connect(transport);
    console.log('Connected.\n');

    // 1. List tools
    console.log('=== Tools available ===');
    const tools = await client.listTools();
    for (const tool of tools.tools) {
        console.log(`  - ${tool.name}`);
        console.log(`    ${(tool.description ?? '').split('\n')[0]?.trim() ?? ''}`);
    }
    console.log('');

    // 2. Search patients
    console.log('=== search_patients(query="park") ===');
    const search = await client.callTool({
        name: 'search_patients',
        arguments: { query: 'park', limit: 5 },
    });
    console.log(extractText(search));
    console.log('');

    // 3. Lookup guideline
    console.log('=== lookup_clinical_guideline(condition="colorectal", patient_age=55) ===');
    const guideline = await client.callTool({
        name: 'lookup_clinical_guideline',
        arguments: { condition: 'colorectal', patient_age: 55 },
    });
    console.log(extractText(guideline));
    console.log('');

    // 4. Check interactions
    console.log('=== check_drug_interactions(["warfarin", "aspirin", "ibuprofen"]) ===');
    const interactions = await client.callTool({
        name: 'check_drug_interactions',
        arguments: { medications: ['warfarin', 'aspirin', 'ibuprofen'] },
    });
    console.log(extractText(interactions));
    console.log('');

    // 5. Lookup payer requirements
    console.log('=== lookup_payer_requirements(payer="aetna", code="45378") ===');
    const payer = await client.callTool({
        name: 'lookup_payer_requirements',
        arguments: { payer: 'aetna', procedure_code: '45378' },
    });
    console.log(extractText(payer));
    console.log('');

    // 6. Find code
    console.log('=== find_code(query="E11.9") ===');
    const code = await client.callTool({
        name: 'find_code',
        arguments: { query: 'E11.9' },
    });
    console.log(extractText(code));

    await client.close();
    console.log('\nDemo complete.');
}

function extractText(result: unknown): string {
    const r = result as { content?: Array<{ type: string; text?: string }> };
    if (!r.content) return '';
    return r.content
        .filter((c) => c.type === 'text' && typeof c.text === 'string')
        .map((c) => c.text as string)
        .join('\n');
}

main().catch((err) => {
    console.error('Demo failed:', err);
    process.exit(1);
});
