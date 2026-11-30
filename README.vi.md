[English](README.md) · **Tiếng Việt**

# sysdesign-blueprint

**Một agent skill vẽ bản thiết kế hệ thống: architecture overview, data flow, delivery pipeline và roadmap, thành những hình gọn gàng theo phong cách editorial, đặt thẳng vào README được.**

Skill chạy trên mọi agent đọc được [định dạng `SKILL.md`](https://agentskills.io) mở: Claude Code, OpenCode, pi, Codex, Hermes Agent và các agent khác. Bạn mô tả hệ thống; agent viết spec hoặc một generator nhỏ, render ra HTML và PNG, kiểm tra hình, rồi sửa theo góp ý của bạn.

![Timelapse: hình system overview được dựng dần từng lane, rồi node, mũi tên, nhãn và packet chạy](examples/demo.gif)

> **Trạng thái:** 0.1, bản phát hành đầu tiên. Cài từ GitHub (clone hoặc file zip của release). Gói npm đã chuẩn bị sẵn nhưng chưa publish.

---

## Demo: nền tảng MLOps phát hiện khuôn mặt, từ đầu đến cuối

Mọi hình dưới đây đều do agent vẽ theo skill này, cho dự án công khai [**face-detection-ml-system**](https://github.com/DucLong06/face-detection-ml-system). Các hình mô tả plan v3 của dự án đó: một MLOps stack chạy local-first (k3s một node, lakehouse, train trên GPU, KServe canary, retrain khi phát hiện drift) xoay quanh một face detector YOLO.

Đầu vào là một bản kế hoạch viết sẵn cộng vài vòng góp ý bằng lời thường của chủ dự án. Đầu ra là năm hình, bộ thiết kế cho plan đó. Hình 1 và 4 dựng lại được từ các spec trong [`examples/face-detect-mlops/specs`](examples/face-detect-mlops/specs) bằng chính generator của skill; ảnh động phía trên được `make_timelapse.py` làm từ hình 1.

### 1. System overview: con người, role và vòng khép kín

![System overview](examples/face-detect-mlops/01-system-overview.png)

Năm lane. Delivery CI/CD nằm ngoài cluster. Data lakehouse, Train (GPU), Serving (CPU) và Observe + drift loop nằm trong khung nét đứt *single-node k3s cluster*. Hàng persona trên cùng gắn cho mỗi người một role chip và một mũi tên hành động đi vào đúng điểm họ bắt đầu (`OPEN PR`, `SCHEDULE INGEST`, `LAUNCH TRAINING`, `POST IMAGE`, `VIEW DASHBOARDS`, `APPROVE PROMOTE`). Một thanh orchestration cho thấy Argo Workflows thực sự điều khiển những gì. Bảng **Keycloak roles** ở cuối hình nói rõ mô hình phân quyền.

### 2. Data medallion: Bronze → Silver → Gold, có version và có gate

![Data medallion](examples/face-detect-mlops/02-data-medallion.png)

Một hàng duy nhất đọc từ trái sang phải. Quality gate đặt ngay trên bước transform (`WRITE IF PASS`), nên người đọc thấy dữ liệu được kiểm *ở đâu*, chứ không chỉ biết là có kiểm. Gold toả ra trên một trục chung tới ba nơi dùng nó: training, drift reference và SQL time-travel.

### 3. Drift → retrain → canary: vòng khép kín có người duyệt

![Drift, retrain, canary](examples/face-detect-mlops/03-drift-retrain-canary.png)

Hình phức tạp nhất của bộ. Traffic chia 95/5 giữa stable và candidate, một job drift chạy mỗi giờ, và một alert kích hoạt workflow retrain. Retrain gồm hai hàng bước, mỗi bước một icon, mỗi mũi tên ghi rõ việc nó làm (`IF BETTER`, `REGISTER @CHALLENGER`, `ROLL OUT 5%`). Bước promote là một **con người** (`SUSPEND FOR REVIEW`, `APPROVE`), không phải một cái hộp.

### 4. Delivery flow: từ lúc push code tới workload đã ký

![Delivery flow](examples/face-detect-mlops/04-delivery-flow.png)

Một trục dọc: `OPEN PR` → `RUN CI` → `SCAN IMAGE` → `PUSH IF CLEAN` → `SIGN DIGEST` → `PULL MANIFESTS` → `APPLY MANIFESTS` → `ADMIT SIGNED ONLY`. Một nhánh phụ nét đứt cho thấy việc pull image và kiểm chữ ký lúc admission. Bản HTML có một packet chạy qua từng chặng, tool nào packet vừa tới thì sáng lên.

### 5. Roadmap: chín phase tới vòng khép kín

![Roadmap](examples/face-detect-mlops/05-roadmap.png)

Mỗi phase là một icon. Mỗi mũi tên ghi thứ phase đó bàn giao (`CLUSTER UP`, `GOLD READY`, `MODEL SIGNED`, `LOOP CLOSED`), các bài tập tuỳ chọn treo bên dưới trên mũi tên nét đứt `OPT IN`. Hình cố ý **không ghi số ngày**, vì nó là thiết kế lâu dài chứ không phải lịch làm việc.

### Prompt đằng sau bộ hình

Agent bắt đầu từ bản kế hoạch dự án và kiểu yêu cầu như sau (diễn đạt lại từ các vòng góp ý thật):

> Vẽ system overview cho plan này. Card để trong suốt, chỉ có icon thôi. Nối các thành phần với nhau cho rõ, và ghi *hành động* lên từng mũi tên thay vì đánh số bước. Dự án đâu chỉ có developer: data scientist là người khởi động training, nên vẽ đủ từng người và role Keycloak của họ. Bỏ phần RAG đi vì chưa làm. Mũi tên tuyệt đối không được đè lên chữ.

Skill biến những góp ý kiểu này thành luật cứng và áp cho mọi hình vẽ sau đó, nhờ vậy năm hình vẫn là một bộ thống nhất.

---

## Skill đúc kết những gì

**Luật style** (kiểm trước mỗi lần render):

1. **Node chỉ có icon.** Không có card nền sau icon, chỉ icon, tên in đậm và một caption font mono. Màu nền chỉ dành cho zone và lane.
2. **Mũi tên ghi hành động.** Mỗi cạnh có ý nghĩa đều nói điều gì xảy ra (`SIGN DIGEST`, `WRITE IF PASS`). Không có badge đánh số, điều kiện viết luôn vào nhãn.
3. **Con người là thành phần chính.** Persona mang role chip. Nếu hệ thống có RBAC/SSO, một bảng role nói rõ ai được làm gì.
4. **Ranh giới trung thực.** Ranh giới cluster, trust và network là khung nét đứt; thứ gì ở ngoài thì vẽ ở ngoài.
5. **Không mũi tên nào đè chữ.** Nhãn nằm trên nền che, cạnh đi qua các rãnh trống, không bao giờ cắt qua caption hay tên node.
6. **Chỉ vẽ cái có thật.** Thành phần chưa build và con số bịa ra không có chỗ trên hình. Hình là bản thiết kế, không phải slide bán hàng.

**Quy trình:**

1. **Brief:** gom plan, các thành phần, những người dùng và role của họ, kèm góp ý nguyên văn của chủ dự án làm nguồn chân lý.
2. **Generate:** viết spec JSON cho `blueprint.py` (hoặc một generator tự chứa cho hình đặc biệt), để hình luôn dựng lại được.
3. **Render:** chụp bằng Chromium headless ở 2x ra PNG cho README. HTML động là tuỳ chọn, có thể quay thành MP4 hoặc GIF.
4. **Check:** `check_figure.py` grep nội dung cấm và ước lượng hình học (chữ tràn khỏi canvas, chữ chồng chữ, đường kẻ cắt qua chữ); sau đó phóng to PNG để xem bằng mắt.
5. **Vòng review:** đưa hình cho reviewer (một model mạnh hơn hoặc một người) kèm review checklist. Mỗi finding thành một bản sửa hoặc một quyết định có ghi lý do.

---

## Cài đặt

Skill chính là thư mục [`skills/sysdesign-blueprint`](skills/sysdesign-blueprint). Copy hoặc symlink nó vào thư mục skills của agent bạn dùng:

| Agent | Thư mục skills |
|---|---|
| Claude Code | `~/.claude/skills/` (hoặc `.claude/skills/` trong một project) |
| OpenCode | `~/.agents/skills/` (OpenCode cũng đọc `~/.config/opencode/skills/`) |
| pi | `~/.agents/skills/` |
| Codex | `~/.agents/skills/` (Codex bản cũ đọc `~/.codex/skills/`) |
| Hermes Agent | `~/.hermes/skills/` |

### Từ bản clone

```bash
git clone https://github.com/DucLong06/sysdesign-blueprint
mkdir -p ~/.claude/skills
ln -s "$PWD/sysdesign-blueprint/skills/sysdesign-blueprint" ~/.claude/skills/sysdesign-blueprint
```

Thay `~/.claude/skills` bằng thư mục của agent bạn trong bảng trên.

### Từ file zip của GitHub Release

Mỗi release có `sysdesign-blueprint-<tag>.zip` và `SHA256SUMS`:

```bash
TAG=v0.1.0
curl -LO https://github.com/DucLong06/sysdesign-blueprint/releases/download/$TAG/sysdesign-blueprint-$TAG.zip
curl -LO https://github.com/DucLong06/sysdesign-blueprint/releases/download/$TAG/SHA256SUMS
sha256sum -c SHA256SUMS
unzip sysdesign-blueprint-$TAG.zip -d ~/.claude/skills    # tạo ra ~/.claude/skills/sysdesign-blueprint
```

### Qua npm (sau khi gói được publish)

Repo đã được sắp xếp theo chuẩn gói skill trên npm (một skill trong `skills/<name>/`, keyword `agent-skill`), nhưng **chưa có trên npm**. Khi gói đã publish:

```bash
npm install --prefix "$HOME/.cache/sysdesign-blueprint" sysdesign-blueprint
cp -r "$HOME/.cache/sysdesign-blueprint/node_modules/sysdesign-blueprint/skills/sysdesign-blueprint" ~/.claude/skills/
```

### Yêu cầu

- Python 3.10+ có Pillow (`python3 -m pip install pillow`)
- Google Chrome hoặc Chromium trong `PATH` (chạy headless, để ra PNG)
- Skill [diagram-design](https://github.com/cathrynlavery/diagram-design) ở commit `795eec4` (xem [Nền tảng](#nền-tảng))
- ffmpeg, chỉ cần khi quay MP4 và GIF

## Cách dùng

Nhờ agent vẽ hình, ví dụ: *"Dùng sysdesign-blueprint vẽ system overview cho kiến trúc của repo này, có đủ các role người dùng."* Agent sẽ làm theo [`SKILL.md`](skills/sysdesign-blueprint/SKILL.md).

Bạn cũng có thể tự chạy các script. Để dựng lại hình demo:

```bash
git clone https://github.com/cathrynlavery/diagram-design
git -C diagram-design checkout 795eec4
DD=diagram-design/skills/diagram-design
S=skills/sysdesign-blueprint/scripts

python3 $S/blueprint.py examples/face-detect-mlops/specs/04-delivery-flow.json --diagram-design $DD --out out
python3 $S/render_png.py out/delivery-flow.html                 # out/delivery-flow.png, 2x
python3 $S/check_figure.py out/delivery-flow.html out/delivery-flow.png

python3 $S/blueprint.py examples/face-detect-mlops/specs/01-system-overview.json --diagram-design $DD --out out
python3 $S/make_timelapse.py out/system-overview.html -o out/demo.gif   # cần ffmpeg
```

| Script | Việc nó làm |
|---|---|
| `blueprint.py` | Spec JSON → HTML có SVG inline. Hai layout: `spine` (chuỗi dọc tự tính vị trí, có packet chạy) và `canvas` (toạ độ ghi rõ). |
| `render_png.py` | HTML → PNG bằng Chromium headless ở 2x; animation bị gỡ ra nên ảnh tĩnh không dính packet đứng hình. |
| `check_figure.py` | Từ cấm (`--ban`), card trắng, badge đánh số, đổ bóng, số ngày ước lượng, chữ tràn canvas, chữ chồng nhau, đường kẻ cắt chữ. Trả exit 1 nếu có bất kỳ finding nào. |
| `capture_mp4.py` | HTML động → MP4, chụp từng frame, để xem chuyển động khi review qua chat. |
| `make_timelapse.py` | Hình làm bằng `blueprint.py` → GIF dựng dần: lane, node, mũi tên, nhãn, rồi packet chạy. |

## Cấu trúc repo

```
sysdesign-blueprint/
├── skills/sysdesign-blueprint/      # skill (đây là phần bạn cài)
│   ├── SKILL.md                     # router: khi nào dùng, 6 luật, quy trình, tóm tắt spec
│   ├── references/
│   │   ├── style-rules.md           # các luật kèm nên/không nên, bảng màu, khoảng cách
│   │   ├── layouts.md               # lane overview, medallion row, closed loop, delivery spine, roadmap
│   │   ├── personas-rbac.md         # hàng persona, role chip, đường SSO, bảng role
│   │   └── review-checklist.md      # một vòng review kiểm gì, và các ý tưởng đã bị loại
│   ├── scripts/                     # blueprint, render_png, check_figure, capture_mp4, make_timelapse
│   └── assets/icons/                # 41 logo công cụ + ICONS.md
├── examples/
│   ├── demo.gif
│   └── face-detect-mlops/           # năm hình + specs/
├── tests/                           # unit test cho check_figure.py
├── docs/RELEASING.md
├── package.json                     # metadata gói skill npm (version chỉ nằm ở đây)
└── CHANGELOG.md
```

## Icon

[`assets/icons`](skills/sysdesign-blueprint/assets/icons) chứa 41 logo công cụ (Argo, Kubernetes, MLflow, Prometheus, …), liệt kê trong [ICONS.md](skills/sysdesign-blueprint/assets/icons/ICONS.md). Mỗi logo là nhãn hiệu (trademark) của chủ sở hữu, ở đây chỉ dùng để minh hoạ node đó là công cụ nào; logo không thuộc phạm vi giấy phép MIT của repo. Icon khái niệm (người, server, bucket) lấy từ diagram-design. Dùng `--icons DIR` nếu muốn vẽ bằng bộ logo của riêng bạn.

## Nền tảng

Ngữ pháp hình ảnh (nền giấy và mực, nét mảnh, đường đi vuông góc, bộ stroke icon và template HTML) đến từ [**cathrynlavery/diagram-design**](https://github.com/cathrynlavery/diagram-design) (MIT). Skill này **không** chép lại nó. Skill khai báo nó là dependency (commit `795eec4`, thư mục `skills/diagram-design`, truyền vào qua `--diagram-design`) và thêm lớp system design lên trên: persona và bảng RBAC, layout lane và ranh giới cho kiến trúc nền tảng, luồng có nhãn hành động, animation packet, bộ kiểm tra hình, và vòng brief → render → review.

## Phát hành

Tag `v*` dựng file zip release kèm checksum; publish lên npm là tuỳ chọn, mặc định tắt. Mỗi release đều được quét trước khi gắn tag (xem [Quét bảo mật](#quét-bảo-mật)). Các bước: [docs/RELEASING.md](docs/RELEASING.md). Thay đổi: [CHANGELOG.md](CHANGELOG.md).

## Quét bảo mật

Mỗi bản release đều được quét bằng hai công cụ trước khi gắn tag, và bảng dưới đây được cập nhật mỗi lần:

- [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector), chế độ tĩnh: `skillspector scan skills/sysdesign-blueprint --no-llm --format json`
- `skill-scan`, script audit riêng của tác giả: Unicode ẩn (zero-width, bidi, tag character), chữ ngoại ngữ lạ, dấu hiệu prompt injection và exfiltration. Script này không public.

Kết quả của bản 0.1.0, quét ngày 2026-11-30 tại commit `3edb6be` (thư mục `skills/sysdesign-blueprint`):

| Công cụ | Version | Kết quả | Finding |
|---|---|---|---|
| SkillSpector (`--no-llm`) | 2.13.7 | risk score 46, severity MEDIUM, recommendation CAUTION | 7: CRITICAL 0, HIGH 0, MEDIUM 7, LOW 0 (0 bị suppress) |
| skill-scan | không có cờ version; sha256 của script `fdcabc78b869…` | quét 11 file text, 0 file có finding (41 icon PNG không phải text nên bị bỏ qua) | 0 |

Bảy finding của SkillSpector, đều mức MEDIUM và đều được giữ nguyên:

| Rule | Vị trí | Vì sao giữ nguyên |
|---|---|---|
| LP3 least privilege | `SKILL.md:1` | Đúng: frontmatter không khai báo permission hay allowed tools. Các script cần shell, Chromium cài sẵn trên máy và, với MP4/GIF, ffmpeg. |
| TM3 unsafe default | `scripts/capture_mp4.py:81`, `scripts/make_timelapse.py:96` | Báo nhầm. Tham số bị đánh dấu là `sandbox=not a.no_sandbox`: sandbox của Chromium mặc định bật, `--no-sandbox` chỉ dùng khi người dùng tự truyền vào (từ commit `a13c49a`). |
| AST4 subprocess | `scripts/capture_mp4.py:82-84`, `scripts/make_timelapse.py:98-100` | Gọi `ffmpeg` bằng danh sách tham số, không có `shell=True`. File chạy được tìm trên máy hoặc do người dùng chỉ định (`--ffmpeg` / `FFMPEG`). |
| TT2 data flow | `scripts/capture_mp4.py:82-84` | Cùng lời gọi trên. Luồng bị đánh dấu là biến môi trường `FFMPEG` quyết định file nào được chạy. Đây là chủ ý: nhờ nó bạn trỏ script tới ffmpeg của mình, nên biến đó ghi gì thì script chạy cái đó. Không có gì đi qua shell. |
| AST4 subprocess | `scripts/render_png.py:37-40` | Chụp màn hình bằng headless Chrome, danh sách tham số, không qua shell, timeout 120 giây. |

Cả hai lần quét đều là kiểm tra tĩnh, không thay cho việc bạn tự đọc skill trước khi cài: `SKILL.md`, phần references và các script đủ ngắn để đọc hết trong một lần.

## Giấy phép

MIT, xem [LICENSE](LICENSE). Logo công cụ thuộc điều khoản của chủ sở hữu (xem [Icon](#icon)). Các hình demo mô tả dự án [face-detection-ml-system](https://github.com/DucLong06/face-detection-ml-system) của cùng tác giả.
