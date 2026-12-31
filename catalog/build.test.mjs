import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

import {
  FAMILIES,
  README_END,
  README_START,
  assignSlugs,
  buildSite,
  devcontainerConfig,
  discoverProjects,
  parseJsonc,
  readmeFallback,
  renderProject,
  syncGeneratedFiles,
  toolChecks,
  updateReadme,
  validate,
} from './build.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const schema = JSON.parse(fs.readFileSync(path.join(here, 'demo.schema.json'), 'utf8'));

const minimal = {
  title: 'Sample demo',
  summary: 'Shows how the catalogue reads a demo manifest.',
  author: { name: 'Sample Author', github: 'sample-author' },
  workloads: ['Microsoft Fabric'],
};

function fixture(files) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'catalogue-'));
  for (const [file, content] of Object.entries(files)) {
    fs.mkdirSync(path.dirname(path.join(root, file)), { recursive: true });
    fs.writeFileSync(path.join(root, file), content);
  }
  return root;
}

test('every published demo.json matches the schema', () => {
  const projects = path.join(here, '..', 'projects');
  for (const contributor of fs.readdirSync(projects)) {
    for (const name of fs.readdirSync(path.join(projects, contributor))) {
      const file = path.join(projects, contributor, name, 'demo.json');
      if (fs.existsSync(file)) assert.deepEqual(validate(schema, JSON.parse(fs.readFileSync(file, 'utf8'))), [], file);
    }
  }
});

test('validation reports missing, unknown and malformed fields', () => {
  const errors = validate(schema, {
    ...minimal,
    summary: undefined,
    author: { name: 'Sample Author', github: '-bad-' },
    workloads: ['Microsoft Fabric', 'Not a product'],
    colour: 'blue',
    codespaces: { workdir: '../outside' },
  });
  assert.ok(errors.includes('summary must be a string'), errors.join('\n'));
  assert.ok(errors.includes('author.github is not in the expected format'));
  assert.ok(errors.some((error) => error.startsWith('workloads[1] must be one of')));
  assert.ok(errors.includes('colour is not a known property'));
  assert.ok(errors.includes('codespaces.workdir is not in the expected format'));
  assert.deepEqual(validate(schema, { ...minimal, codespaces: { workdir: '.' } }), []);
});

test('every workload in the schema has a palette family', () => {
  const families = Object.values(FAMILIES).flat();
  for (const workload of schema.properties.workloads.items.enum) assert.ok(families.includes(workload), workload);
});

test('the README fallback reads the title and first plain paragraph', () => {
  const result = readmeFallback(
    '# My **demo**\n\n> Demo only.\n\n- not this\n\nUses [Fabric](https://example.org) and `fabric_env.py` to load\ndata.\n\nSecond paragraph.',
  );
  assert.deepEqual(result, { title: 'My demo', summary: 'Uses Fabric and fabric_env.py to load data.' });
});

test('slugs get the contributor prefix only when project names collide', () => {
  const projects = assignSlugs([
    { contributor: 'anna', name: 'Sales Demo' },
    { contributor: 'bjorn', name: 'sales-demo' },
    { contributor: 'anna', name: 'other' },
  ]);
  assert.deepEqual(
    projects.map((project) => project.slug),
    ['anna-sales-demo', 'bjorn-sales-demo', 'other'],
  );
});

test('a Codespaces configuration installs the requested tools and opens the project', () => {
  const config = devcontainerConfig({
    title: 'Sample demo',
    dir: 'projects/anna/sales demo',
    workdirPath: 'projects/anna/sales demo/code',
    codespaces: {
      tools: ['dotnet-8', 'go-sqlcmd', 'dotnet-10', 'azure-cli'],
      packages: ['zip'],
      setup: 'npm ci',
      ports: [{ port: 5000, label: 'App' }],
    },
  });
  assert.deepEqual(config.build, { dockerfile: '../Dockerfile' });
  assert.deepEqual(config.features['ghcr.io/devcontainers/features/dotnet:2'], { version: '10.0', additionalVersions: '8.0' });
  assert.equal(config.onCreateCommand, 'bash .devcontainer/install-tools.sh --apt zip go-sqlcmd');
  assert.equal(config.postCreateCommand, "cd 'projects/anna/sales demo/code' && npm ci");
  assert.deepEqual(config.customizations.codespaces.openFiles, ['projects/anna/sales demo/README.md']);
  assert.equal(
    config.customizations.vscode.settings['terminal.integrated.cwd'],
    '${workspaceFolder}/projects/anna/sales demo/code',
  );
  assert.equal(
    toolChecks(config),
    "set -euo pipefail\npython --version\ngh --version\naz version --query '\"azure-cli\"' --output tsv\ndotnet --list-sdks | grep '^10[.]'\ndotnet --list-sdks | grep '^8[.]'\nsqlcmd --version\n",
  );
});

test('the README table is replaced between the markers and nowhere else', () => {
  const project = {
    title: 'A | B',
    summary: 'Uses <b>HTML</b>, a\\|b.',
    workloads: ['Azure SQL'],
    dir: 'projects/anna/demo',
    pageUrl: 'https://example.org/demo/',
    codespacesUrl: 'https://codespaces.new/x/y',
    source: null,
  };
  const readme = `Intro\n${README_START}\nold table\n${README_END}\nOutro\n`;
  const updated = updateReadme(readme, [project]);
  assert.match(updated, /^Intro\n<!-- catalogue:start -->\n\| Demo \|/);
  assert.ok(updated.includes('| [A \\| B](https://example.org/demo/) | Uses &lt;b>HTML&lt;/b>, a\\\\\\|b. | Azure SQL |'), updated);
  assert.match(updated, /<!-- catalogue:end -->\nOutro\n$/);
  assert.equal(updateReadme(updated, [project]), updated);
  assert.throws(() => updateReadme('No markers', [project]), /must contain/);
});

test('demo pages escape text from demo.json', () => {
  const html = renderProject({
    slug: 'x',
    title: '<script>alert(1)</script>',
    summary: 'Summary with "quotes" & `code`',
    authorName: 'Author',
    authorGithub: 'author',
    workloads: ['Azure SQL'],
    tags: [],
    deploysTo: null,
    tryWithoutCloud: null,
    prerequisites: ['Use `az login` <now>'],
    cost: null,
    steps: [{ title: 'Run', run: 'echo "<b>"' }],
    source: null,
    codespaces: null,
    dir: 'projects/anna/x',
    workdirPath: 'projects/anna/x',
    pageUrl: 'https://example.org/x/',
    readmeUrl: 'https://example.org/readme',
    treeUrl: 'https://example.org/tree',
    codespacesUrl: 'https://codespaces.new/x/y',
    updated: null,
    zipSize: null,
  });
  assert.ok(!html.includes('<script>alert'));
  assert.match(html, /<dt>Author<\/dt><dd><a href="https:\/\/github\.com\/author">Author<\/a>.*Contact Hanif Tadjik by <a href="mailto:haniftadjik@microsoft\.com">email<\/a> or connect on <a href="https:\/\/www\.linkedin\.com\/in\/hanif-tadjik\/">LinkedIn<\/a>\./s);
  assert.ok(html.includes('&lt;script&gt;alert(1)&lt;/script&gt;'));
  assert.ok(html.includes('<li>Use <code>az login</code> &lt;now&gt;</li>'));
  assert.ok(html.includes('echo &quot;&lt;b&gt;&quot;'));
});

test('discovery lists README folders, falls back without demo.json and rejects invalid manifests', () => {
  const root = fixture({
    'projects/anna/with-manifest/README.md': '# Ignored\n',
    'projects/anna/with-manifest/demo.json': JSON.stringify(minimal),
    'projects/anna/readme-only/README.md': '# Readme only\n\nA demo described only by its README file.\n',
    'projects/anna/broken/README.md': '# Broken\n',
    'projects/anna/broken/demo.json': JSON.stringify({ ...minimal, workloads: [] }),
    'projects/anna/null/README.md': '# Null\n',
    'projects/anna/null/demo.json': 'null',
    'projects/anna/empty/notes.txt': 'no README',
  });
  const { projects, errors, warnings } = discoverProjects(root, schema);
  assert.deepEqual(
    projects.map((project) => [project.title, project.summary, project.hasManifest]),
    [
      ['Readme only', 'A demo described only by its README file.', false],
      ['Sample demo', minimal.summary, true],
    ],
  );
  assert.deepEqual(errors, [
    { file: 'projects/anna/broken/demo.json', message: 'workloads needs at least 1 item' },
    { file: 'projects/anna/null/demo.json', message: 'demo.json must be an object' },
  ]);
  assert.deepEqual(
    warnings.map((warning) => warning.file),
    ['projects/anna/empty', 'projects/anna/readme-only/README.md'],
  );
});

test('stale generated Codespaces configurations are reported, then removed', () => {
  const root = fixture({
    'README.md': `${README_START}\n${README_END}\n`,
    'projects/anna/demo/README.md': '# Demo\n',
    'projects/anna/demo/code/app.py': '',
    'projects/anna/demo/demo.json': JSON.stringify({ ...minimal, codespaces: {} }),
    '.devcontainer/old-demo/devcontainer.json': '// Generated by catalog/build.mjs from a removed demo.\n{}\n',
    '.devcontainer/custom/devcontainer.json': '{ "name": "Written by hand" }\n',
  });
  const { projects } = discoverProjects(root, schema);
  const stale = '.devcontainer/old-demo/devcontainer.json';
  assert.ok(syncGeneratedFiles(root, projects, { check: true }).includes(stale));
  assert.ok(fs.existsSync(path.join(root, stale)));
  syncGeneratedFiles(root, projects, { check: false });
  assert.ok(!fs.existsSync(path.join(root, '.devcontainer/old-demo')));
  assert.ok(fs.existsSync(path.join(root, '.devcontainer/custom/devcontainer.json')));
  assert.equal(parseJsonc(fs.readFileSync(path.join(root, '.devcontainer/demo/devcontainer.json'), 'utf8')).name, 'Sample demo');
  assert.deepEqual(syncGeneratedFiles(root, projects, { check: true }), []);
});

test('the site build replaces only an output folder that it created', () => {
  const root = fixture({
    'projects/anna/demo/README.md': '# Demo\n\nA demo described by its README.\n',
    'keep/notes.txt': 'Not build output',
  });
  const { projects } = discoverProjects(root, schema);
  assert.throws(() => buildSite(projects, { root, out: root }), /didn't create/);
  assert.throws(() => buildSite(projects, { root, out: path.join(root, 'keep') }), /didn't create/);
  assert.ok(fs.existsSync(path.join(root, 'keep/notes.txt')));
  const out = path.join(root, 'site');
  buildSite(projects, { root, out });
  fs.writeFileSync(path.join(out, 'stale.html'), '');
  buildSite(projects, { root, out });
  assert.ok(fs.existsSync(path.join(out, 'demo/index.html')));
  assert.ok(!fs.existsSync(path.join(out, 'stale.html')));
});
