# Example: fail CI on a size budget

This build busts its budget on purpose: the `vendors` chunk is ~205 KB
(moment.js + chart.js) against a 180 KB cap.

## Run it

```bash
bundlens budget stats.json --config bundlens.toml
echo "exit code: $?"   # 1
```

Output:

```text
✗ total: 291 KB > 260 KB (over by 31 KB)
✗ vendors: 205.1 KB > 180 KB (over by 25.1 KB)
```

## In GitHub Actions

```yaml
- name: Check bundle budget
  run: |
    npm run build        # emits dist/stats.json
    pipx run bundlens budget dist/stats.json --config bundlens.toml
```

Because the command returns a non-zero exit code, the step — and the whole job —
fails when the bundle grows past the budget. Pair it with `bundlens diff` on a
pull request to post a size delta as a comment.

## Fixing the failure

Swap `moment` for a lighter date library (e.g. `dayjs`) or raise the cap in
`bundlens.toml` if the growth is intentional.
