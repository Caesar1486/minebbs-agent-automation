"""05 提交编辑表单，跳回资源详情页后核对正文渲染。

提交按钮在当前表单内按文案「提交」定位，不写死坐标。
提交后提示「内容正在审核中，当前仅自己可见」是正常状态，不是失败。
"""

import time

import aha_browser_use as bu

# 占位符：替换为真实资源详情页（提交后会跳回这里）
RESOURCE_URL = "https://<site>/resources/<slug.id>/"

SUBMIT_SCRIPT = """(() => {
  const ta = document.querySelector('textarea[name=description_html]');
  const form = ta.closest('form');
  const btn = Array.from(form.querySelectorAll('button[type=submit]'))
    .find((x) => (x.innerText || '').trim() === '提交');
  if (!btn) return 'NO_SUBMIT_BUTTON';
  btn.click();
  return 'SUBMITTED';
})()"""

VERIFY_SCRIPT = """(() => ({
  url: location.href,
  review: document.body.innerText.includes('审核中'),
  h3: document.querySelectorAll('.resource-description h3, .bbWrapper h3').length,
  ul: document.querySelectorAll('.resource-description ul, .bbWrapper ul').length,
  ol: document.querySelectorAll('.resource-description ol, .bbWrapper ol').length,
  pre: document.querySelectorAll('.resource-description pre, .bbWrapper pre').length
}))()"""


def main() -> dict:
    status = bu.js(SUBMIT_SCRIPT)
    print("submit:", status)

    time.sleep(2.5)
    # 等待跳回详情页；若仍停在编辑页，重新观察是否有校验报错
    bu.wait_for_load(timeout=6)

    verify = bu.js(VERIFY_SCRIPT)
    print(verify)
    return {"raw": verify}


if __name__ == "__main__":
    main()
