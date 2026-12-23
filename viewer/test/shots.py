import pathlib
p = pathlib.Path('test/browser.mjs'); t = p.read_text()
a = "    await webCard.getByText(/^Il comando non la dichiara\\./).waitFor();\n"
assert t.count(a) == 1
b = "    await startPort.fill('70000');\n"
assert t.count(b) == 1
t = t.replace(a, a + "    await found.screenshot({ path: 'shots/verify.png' });\n")
t = t.replace(b, """    await page.route('**/api/app/foresee', route => route.fulfill({ json: { starts: [{ root: 'web', state: 'incomplete', reasons: [
      { kind: 'process_port', state: 'to_verify', about: 'port' }, { kind: 'image_outside_project', state: 'incomplete' },
      { kind: 'value_missing', state: 'incomplete', about: 'DATABASE_URL' },
      { kind: 'companion_unresolved', state: 'to_verify', about: 'docker-compose.yml', gap: 'manifest_unreadable' }] }] } }), { times: 1 });
    await startPort.fill('5000');
    await startPort.blur();
    await webCard.getByText('Incompleto', { exact: true }).waitFor();
    await found.screenshot({ path: 'shots/incomplete.png' });
    const wide = page.viewportSize();
    await page.setViewportSize({ width: 390, height: 844 });
    await webCard.screenshot({ path: 'shots/phone.png' });
    await page.setViewportSize(wide);
""" + b)
p.write_text(t)
