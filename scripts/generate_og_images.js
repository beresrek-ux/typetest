/**
 * 카톡/트위터 등 링크 미리보기용 og:image 20장(4카테고리 x 5티어)을
 * 미리 캡처해서 quiz/static/quiz/og/{slug}-{tier_code}.png 로 저장한다.
 *
 * og:image는 요청마다 동적 생성할 필요가 없는 정적 콘텐츠라서
 * (문항/티어 문구가 바뀔 때만 다시 만들면 됨) 빌드 산출물이 아니라
 * 저장소에 커밋해두는 정적 에셋으로 취급한다.
 *
 * 사용법:
 *   1) python manage.py runserver 로 로컬 서버를 띄운 상태에서
 *   2) node scripts/generate_og_images.js [base_url]
 *      base_url 기본값: http://127.0.0.1:8000
 *
 * 의존성: Playwright(playwright-core) + 로컬에 설치된 Chrome/Chromium.
 * 이 저장소 자체의 npm 의존성으로 관리하지 않고, 필요할 때만 쓰는
 * 개발자 도구 스크립트라 PLAYWRIGHT_CHROME_PATH 환경변수로 크롬 실행파일
 * 경로를 지정한다 (기본값은 Windows 표준 설치 경로).
 */
const path = require("path");
const fs = require("fs");

let chromium;
const candidatePaths = [
  process.env.PLAYWRIGHT_CORE_PATH,
  "playwright-core", // 일반적으로 설치돼 있다면 이 경로로 resolve 됨
  // @playwright/mcp를 전역 설치해뒀다면 그 안의 playwright-core를 재사용
  path.join(
    process.env.APPDATA || "",
    "npm",
    "node_modules",
    "@playwright",
    "mcp",
    "node_modules",
    "playwright-core"
  ),
].filter(Boolean);

for (const p of candidatePaths) {
  try {
    chromium = require(p).chromium;
    break;
  } catch (e) {
    /* 다음 후보 시도 */
  }
}
if (!chromium) {
  console.error(
    "playwright-core를 찾을 수 없습니다. `npm install -g playwright-core` 하거나 " +
      "PLAYWRIGHT_CORE_PATH 환경변수로 require 가능한 경로를 지정하세요."
  );
  process.exit(1);
}

const BASE_URL = process.argv[2] || "http://127.0.0.1:8000";
const CHROME_PATH =
  process.env.PLAYWRIGHT_CHROME_PATH ||
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const OUT_DIR = path.join(__dirname, "..", "quiz", "static", "quiz", "og");

// quiz/data.py 의 CATEGORIES 순서/코드와 맞춰야 함
const CATEGORIES = ["love", "work", "friends", "money"];
const TIER_CODES = ["T1", "T2", "T3", "T4", "T5"];

(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const browser = await chromium.launch({ executablePath: CHROME_PATH, headless: true });
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });

  let ok = 0;
  let fail = 0;
  for (const slug of CATEGORIES) {
    for (const code of TIER_CODES) {
      const url = `${BASE_URL}/${slug}/og/${code}/`;
      try {
        const res = await page.goto(url, { waitUntil: "networkidle" });
        if (!res || res.status() >= 400) {
          throw new Error(`HTTP ${res ? res.status() : "no response"}`);
        }
        const outPath = path.join(OUT_DIR, `${slug}-${code.toLowerCase()}.png`);
        await page.screenshot({ path: outPath, clip: { x: 0, y: 0, width: 1200, height: 630 } });
        console.log(`OK  ${slug}-${code.toLowerCase()}.png`);
        ok++;
      } catch (e) {
        console.error(`FAIL ${slug}/${code}: ${e}`);
        fail++;
      }
    }
  }

  await browser.close();
  console.log(`\n완료: 성공 ${ok}장, 실패 ${fail}장`);
  process.exit(fail > 0 ? 1 : 0);
})();
