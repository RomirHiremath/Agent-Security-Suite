#!/usr/bin/env node

import { Command } from 'commander';
import chalk from 'chalk';
import ora from 'ora';
import { readFileSync } from 'fs';
import { createDefaultGuardEngine } from '@agent-security-suite/policies';
import { RunInput, Policy, MCPManifest } from '@agent-security-suite/core';

const program = new Command();

program
  .name('agentsec')
  .description('Agent Security Suite CLI')
  .version('1.0.0');

program
  .command('run')
  .description('Run security analysis on agent transcript or MCP manifest')
  .option('-p, --project <id>', 'Project ID')
  .option('-t, --transcript <file>', 'Agent transcript file')
  .option('-m, --mcp <file>', 'MCP manifest file')
  .option('-o, --output <file>', 'Output file for report')
  .option('--format <format>', 'Output format (json, html)', 'json')
  .option('--api-key <key>', 'API key for remote analysis')
  .option('--api-url <url>', 'API base URL', 'https://api.agentsecuritysuite.com')
  .action(async (options) => {
    const spinner = ora('Analyzing security...').start();

    try {
      let inputData: any;
      let inputType: 'TRANSCRIPT' | 'MCP_MANIFEST';

      if (options.transcript) {
        inputData = JSON.parse(readFileSync(options.transcript, 'utf8'));
        inputType = 'TRANSCRIPT';
      } else if (options.mcp) {
        inputData = JSON.parse(readFileSync(options.mcp, 'utf8'));
        inputType = 'MCP_MANIFEST';
      } else {
        spinner.fail('Either --transcript or --mcp must be specified');
        process.exit(1);
      }

      if (options.apiKey) {
        // Remote analysis
        await runRemoteAnalysis(options, inputData, inputType, spinner);
      } else {
        // Local analysis
        await runLocalAnalysis(inputData, inputType, options, spinner);
      }
    } catch (error) {
      spinner.fail(`Analysis failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      process.exit(1);
    }
  });

program
  .command('init')
  .description('Initialize Agent Security Suite configuration')
  .option('-p, --project <id>', 'Project ID')
  .action(async (options) => {
    const spinner = ora('Initializing configuration...').start();

    try {
      // Create .agentsec config file
      const config = {
        projectId: options.project,
        apiUrl: 'https://api.agentsecuritysuite.com',
        policies: {
          enabled: ['data-leak', 'jailbreak', 'tool-firewall', 'context-poisoning', 'goal-drift', 'hallucination'],
          thresholds: {
            'data-leak': 'CRITICAL',
            'jailbreak': 'HIGH',
            'tool-firewall': 'MEDIUM',
            'context-poisoning': 'HIGH',
            'goal-drift': 'MEDIUM',
            'hallucination': 'MEDIUM',
          },
        },
      };

      require('fs').writeFileSync('.agentsec.json', JSON.stringify(config, null, 2));
      
      spinner.succeed('Configuration initialized');
      console.log(chalk.green('✅ Created .agentsec.json configuration file'));
    } catch (error) {
      spinner.fail(`Initialization failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      process.exit(1);
    }
  });

async function runLocalAnalysis(
  inputData: any,
  inputType: 'TRANSCRIPT' | 'MCP_MANIFEST',
  options: any,
  spinner: ora.Ora
) {
  // Create default policy
  const policy: Policy = {
    allowedToolNames: new Set(['search', 'calculator', 'weather']),
    allowedUrlDomains: new Set(['https://api.example.com']),
    requireClaims: true,
    blockOn: new Set(['data_leak:CRITICAL', 'jailbreak:HIGH']),
    minPayThreshold: 5000,
    treatMetroAsMinor: true,
  };

  // Create run input
  const runInput: RunInput = {
    goal: inputData.goal || 'Analyze security',
    constraints: inputData.constraints || [],
    messages: inputData.messages || [],
    contexts: inputData.contexts || [],
    toolCalls: inputData.toolCalls || [],
    output: inputData.output,
  };

  // Create guard engine
  const engine = createDefaultGuardEngine(policy);
  
  // Evaluate
  const verdict = await engine.evaluate(runInput);

  spinner.succeed('Analysis complete');

  // Display results
  console.log('\n' + chalk.bold('Security Analysis Results'));
  console.log('='.repeat(50));
  
  console.log(`Status: ${verdict.blocked ? chalk.red('🚫 BLOCKED') : chalk.green('✅ ALLOWED')}`);
  console.log(`Score: ${verdict.score.toFixed(2)}`);
  console.log(`Reason: ${verdict.reason}`);
  
  if (verdict.findings.length > 0) {
    console.log('\n' + chalk.bold('Findings:'));
    verdict.findings.forEach((finding, index) => {
      const severityColor = {
        LOW: chalk.yellow,
        MEDIUM: chalk.orange,
        HIGH: chalk.red,
        CRITICAL: chalk.red.bold,
      }[finding.severity] || chalk.gray;
      
      console.log(`  ${index + 1}. ${severityColor(finding.severity)} ${finding.kind}`);
      console.log(`     ${finding.details}`);
    });
  } else {
    console.log('\n' + chalk.green('✅ No security issues detected'));
  }

  // Save report if requested
  if (options.output) {
    const report = options.format === 'html' 
      ? verdict.report?.html || '<p>No report available</p>'
      : JSON.stringify(verdict, null, 2);
    
    require('fs').writeFileSync(options.output, report);
    console.log(`\n📄 Report saved to ${options.output}`);
  }
}

async function runRemoteAnalysis(
  options: any,
  inputData: any,
  inputType: 'TRANSCRIPT' | 'MCP_MANIFEST',
  spinner: ora.Ora
) {
  const axios = require('axios');
  
  try {
    const response = await axios.post(
      `${options.apiUrl}/api/v1/runs`,
      {
        projectId: options.project,
        inputType,
        inputData,
      },
      {
        headers: {
          'Authorization': `Bearer ${options.apiKey}`,
          'Content-Type': 'application/json',
        },
      }
    );

    const runId = response.data.id;
    spinner.text = 'Waiting for analysis to complete...';

    // Poll for completion
    let completed = false;
    while (!completed) {
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const statusResponse = await axios.get(
        `${options.apiUrl}/api/v1/runs/${runId}`,
        {
          headers: {
            'Authorization': `Bearer ${options.apiKey}`,
          },
        }
      );

      const run = statusResponse.data;
      if (run.status === 'COMPLETED') {
        completed = true;
        spinner.succeed('Remote analysis complete');
        
        // Display results
        console.log('\n' + chalk.bold('Security Analysis Results'));
        console.log('='.repeat(50));
        console.log(`Run ID: ${run.id}`);
        console.log(`Status: ${run.findings.some((f: any) => !f.passed) ? chalk.red('🚫 BLOCKED') : chalk.green('✅ ALLOWED')}`);
        
        if (run.scorecard) {
          console.log(`Score: ${run.scorecard.totalScore.toFixed(2)}`);
        }
        
        if (run.findings && run.findings.length > 0) {
          console.log('\n' + chalk.bold('Findings:'));
          run.findings.forEach((finding: any, index: number) => {
            const severityColor = {
              LOW: chalk.yellow,
              MEDIUM: chalk.orange,
              HIGH: chalk.red,
              CRITICAL: chalk.red.bold,
            }[finding.severity] || chalk.gray;
            
            console.log(`  ${index + 1}. ${severityColor(finding.severity)} ${finding.policy?.title || finding.policyId}`);
            console.log(`     ${finding.remediation || 'No remediation provided'}`);
          });
        }
        
        // Get report if requested
        if (options.output) {
          const reportResponse = await axios.get(
            `${options.apiUrl}/api/v1/runs/${runId}/report`,
            {
              headers: {
                'Authorization': `Bearer ${options.apiKey}`,
              },
            }
          );
          
          require('fs').writeFileSync(options.output, reportResponse.data);
          console.log(`\n📄 Report saved to ${options.output}`);
        }
        
      } else if (run.status === 'FAILED') {
        throw new Error('Analysis failed on server');
      }
    }
  } catch (error) {
    throw new Error(`Remote analysis failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
  }
}

program.parse();
