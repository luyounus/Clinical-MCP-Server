/**
 * Clinical workflow demo: chain multiple MCP tool calls into a realistic
 * pre-visit prep flow that a clinical AI agent would run.
 *
 * Scenario: a 55 year old patient is coming in next week. The agent needs to:
 *   1. Find the patient in the system
 *   2. Look up screening guidelines applicable to their age
 *   3. Check their current medications for interactions
 *   4. If a procedure is being considered, look up payer requirements
 *
 * This is the shape of a real Forward Deployed Engineer demo: composable
 * primitives, business workflow on top.
 */

import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

async function main(): Promise<void> {
    const transport = new StdioClientTransport({ command: 'clinical-mcp-server' });
    const client = new Client(
        { name: 'clinical-workflow-demo', version: '0.1.0' },
        { capabilities: {} }
    );
    await client.connect(transport);

    console.log('=== Clinical Pre-Visit Prep Workflow ===\n');

    // Step 1: Find the patient
    console.log('Step 1, find patient by MRN...');
    const patientResult = await call(client, 'search_patients', { query: 'MRN-004' });
    const patientData = JSON.parse(patientResult);
    const patient = patientData.patients[0];
    if (!patient) {
        console.log('Patient not found, aborting.');
        await client.close();
        return;
    }
    const age = computeAge(patient.dob);
    console.log(`  Found: ${patient.name}, age ${age}, ${patient.insurance_payer}\n`);

    // Step 2: Find applicable screening guidelines for this age
    console.log('Step 2, applicable screening guidelines...');
    const guidelinesResult = await call(client, 'lookup_clinical_guideline', {
        condition: 'screening',
        patient_age: age,
    });
    const guidelinesData = JSON.parse(guidelinesResult);
    for (const g of guidelinesData.guidelines) {
        console.log(`  - ${g.source}: ${g.title} (grade ${g.grade ?? 'n/a'})`);
    }
    console.log('');

    // Step 3: Check interactions on a hypothetical med list
    console.log('Step 3, check drug interactions on current medications...');
    const interactionsResult = await call(client, 'check_drug_interactions', {
        medications: ['metformin', 'lisinopril', 'aspirin', 'warfarin'],
    });
    const interactionsData = JSON.parse(interactionsResult);
    console.log(`  Pairs checked: ${interactionsData.checked_count}`);
    if (interactionsData.interactions.length === 0) {
        console.log('  No interactions found.');
    } else {
        for (const i of interactionsData.interactions) {
            console.log(`  ${i.severity.toUpperCase()}: ${i.drug_a} + ${i.drug_b}`);
            console.log(`    Recommendation: ${i.recommendation}`);
        }
    }
    console.log('');

    // Step 4: Look up payer requirements for the procedure
    console.log('Step 4, payer requirements for screening colonoscopy (45378)...');
    const payerResult = await call(client, 'lookup_payer_requirements', {
        payer: patient.insurance_payer,
        procedure_code: '45378',
    });
    const payerData = JSON.parse(payerResult);
    if (payerData.found) {
        const req = payerData.requirement;
        console.log(`  Prior auth required: ${req.prior_auth_required}`);
        if (req.prior_auth_required) {
            console.log(`  Documentation needed: ${req.documentation_required.join(', ')}`);
            console.log(`  Typical turnaround: ${req.typical_turnaround_days} days`);
        }
    } else {
        console.log('  No requirement on file for this payer + procedure combination.');
    }

    console.log('\n=== Workflow complete ===');
    console.log('A real agent would now generate a pre-visit summary for the clinician.');

    await client.close();
}

async function call(
    client: Client,
    name: string,
    args: Record<string, unknown>
): Promise<string> {
    const result = await client.callTool({ name, arguments: args });
    const r = result as { content?: Array<{ type: string; text?: string }> };
    if (!r.content) return '';
    return r.content
        .filter((c) => c.type === 'text' && typeof c.text === 'string')
        .map((c) => c.text as string)
        .join('\n');
}

function computeAge(dob: string): number {
    const birth = new Date(dob);
    const now = new Date();
    let age = now.getFullYear() - birth.getFullYear();
    const m = now.getMonth() - birth.getMonth();
    if (m < 0 || (m === 0 && now.getDate() < birth.getDate())) age--;
    return age;
}

main().catch((err) => {
    console.error('Workflow failed:', err);
    process.exit(1);
});
