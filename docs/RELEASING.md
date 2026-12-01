# Releasing

[English](#english) · [Tiếng Việt](#tiếng-việt)

## English

`main` is protected (pull requests only, linear history), so a release is a version
bump that lands through a PR, followed by a tag. The tag drives
[`.github/workflows/release.yml`](../.github/workflows/release.yml).

### 1. Prepare the release on a branch

1. Pick the version (SemVer). The version lives **only** in `package.json`; `SKILL.md` carries none.
2. Bump it: `npm version 0.2.0 --no-git-tag-version`.
3. Add a section to `CHANGELOG.md` with the date and what changed.
4. Run the checks locally:
   ```bash
   python3 -m unittest discover -s tests
   skills-ref validate skills/sysdesign-blueprint
   npm pack --dry-run          # must list skills/sysdesign-blueprint/SKILL.md
   skillspector scan skills/sysdesign-blueprint --no-llm --format json > /tmp/skillspector.json
   ```
   Read every HIGH or CRITICAL SkillSpector finding before going on. Keep the report out of the repository.
5. **Required:** once `skills/sysdesign-blueprint` is final and committed, run the second scanner on it as well, then update the Security scan tables in `README.md` and `README.vi.md` from both reports (version, commit scanned, score/severity/recommendation, findings per level, and a line for every remaining finding):
   ```bash
   skill-scan skills/sysdesign-blueprint
   ```
   The commit to record is the one you scanned; the README edit lands after it, so it can never be the release commit itself. Do not tag while either README shows an older version, or if this prints anything:
   ```bash
   git diff --stat <commit in the README> HEAD -- skills/sysdesign-blueprint
   ```
6. Commit (`chore(release): 0.2.0`), push the branch, open a PR, wait for CI, merge.

### 2. Tag

```bash
git switch main && git pull
git tag -a v0.2.0 -m "v0.2.0"
git push origin v0.2.0
```

The release workflow then:

1. fails if `package.json` version is not the tag without its `v`;
2. validates the skill with `skills-ref` (pinned revision);
3. zips `skills/sysdesign-blueprint` into `sysdesign-blueprint-v0.2.0.zip` (one top-level `sysdesign-blueprint/` folder) and writes `SHA256SUMS`;
4. creates the GitHub Release with generated notes and both files attached;
5. publishes to npm **only** when the repository variable `NPM_PUBLISH` is `true`.

If a step fails, fix it on a branch, merge, delete the tag (`git push origin :refs/tags/v0.2.0`, `git tag -d v0.2.0`) and tag again.

### 3. npm

The package is not on npm yet. The first publish is done by hand, because npm
trusted publishing can only be configured for a package that already exists.

**First publish (once, by hand)**

1. Create an npm account at npmjs.com and turn on two-factor authentication.
2. `npm login`
3. From a clean checkout of the tagged commit: `npm pack --dry-run` and read the file list (only `skills/`, the READMEs, `LICENSE`, `package.json`).
4. `npm publish --access public`

**Then switch to trusted publishing (OIDC, no token stored in GitHub)**

1. On npmjs.com open the package → Settings → Trusted Publisher → GitHub Actions, and enter:
   - Organization or user: `DucLong06`
   - Repository: `sysdesign-blueprint`
   - Workflow filename: `release.yml`
   - Environment: leave empty
2. In the GitHub repository: Settings → Secrets and variables → Actions → Variables → New repository variable `NPM_PUBLISH` = `true`.
3. Optional, once a trusted release went through: in the npm package settings, disallow publishing with tokens.

From then on every `v*` tag also runs `npm publish --provenance --access public` from
the workflow, with `id-token: write` and no `NPM_TOKEN` secret. To pause npm releases,
set `NPM_PUBLISH` to anything other than `true`.

## Tiếng Việt

`main` được bảo vệ (chỉ nhận PR, lịch sử tuyến tính), nên phát hành gồm hai bước: tăng version qua một PR, rồi gắn tag. Tag sẽ chạy workflow `release.yml`.

1. **Chuẩn bị trên nhánh riêng:** version chỉ nằm trong `package.json` (`npm version X.Y.Z --no-git-tag-version`); thêm mục mới vào `CHANGELOG.md`; chạy unit test, `skills-ref validate`, `npm pack --dry-run` (phải có `skills/sysdesign-blueprint/SKILL.md`) và `skillspector scan ... --no-llm`, đọc kỹ mọi finding HIGH/CRITICAL, không commit report. **Bắt buộc:** khi `skills/sysdesign-blueprint` đã chốt và đã commit, chạy thêm `skill-scan skills/sysdesign-blueprint`, rồi cập nhật bảng Quét bảo mật trong cả `README.md` và `README.vi.md` theo hai report (version, commit đã quét, score/severity/recommendation, số finding theo mức, giải thích từng finding còn lại). Commit ghi vào README là commit đã quét; phần sửa README nằm sau nó nên không thể là chính commit release. Chưa được gắn tag nếu README còn ghi version cũ, hoặc nếu `git diff --stat <commit trong README> HEAD -- skills/sysdesign-blueprint` in ra bất cứ gì. Commit `chore(release): X.Y.Z`, mở PR, chờ CI xanh rồi merge.
2. **Gắn tag** trên `main`: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z`. Workflow kiểm version khớp tag, validate skill, đóng zip `sysdesign-blueprint-vX.Y.Z.zip` kèm `SHA256SUMS`, tạo GitHub Release có release notes tự sinh. Hỏng bước nào thì sửa qua PR, xoá tag và gắn lại.
3. **npm:** gói chưa được publish. Lần đầu làm tay: tạo tài khoản npmjs.com, bật 2FA, `npm login`, `npm pack --dry-run` để soát danh sách file, rồi `npm publish --access public`. Sau đó cấu hình Trusted Publisher trên npmjs.com (GitHub Actions, user `DucLong06`, repo `sysdesign-blueprint`, workflow `release.yml`) và đặt repository variable `NPM_PUBLISH=true` trên GitHub. Từ đó mỗi tag `v*` sẽ tự `npm publish --provenance --access public` qua OIDC, không cần lưu token. Muốn tạm dừng thì đổi `NPM_PUBLISH` khác `true`.
