/* ロボタクシー実践ラボ 登録フォーム
   置き方：<div data-rl-form="mailmag"></div> または <div data-rl-form="pdf"></div> を書き、このファイルを読み込む */
(function () {
  var ENDPOINT = '/mailer/subscribe.php';
  var css =
    '.rlf{border:1px solid #d7dde5;border-radius:12px;padding:22px 20px;background:#fff;max-width:560px}' +
    '.rlf label{display:block;font-size:14px;font-weight:700;margin:14px 0 6px;color:#1F3A5F}' +
    '.rlf label:first-of-type{margin-top:0}' +
    '.rlf .req{color:#c0392b;font-size:12px;margin-left:6px}' +
    '.rlf .opt{color:#6b7785;font-size:12px;font-weight:400;margin-left:6px}' +
    '.rlf input[type=text],.rlf input[type=email]{width:100%;box-sizing:border-box;padding:11px 12px;font-size:16px;border:1px solid #c5ced9;border-radius:8px}' +
    '.rlf .chk{display:flex;gap:10px;align-items:flex-start;margin-top:16px;font-size:14px;font-weight:400;color:#222}' +
    '.rlf .chk input{margin-top:4px;width:18px;height:18px}' +
    '.rlf button{margin-top:20px;width:100%;padding:14px;font-size:16px;font-weight:700;color:#fff;background:#007AFF;border:0;border-radius:10px;cursor:pointer}' +
    '.rlf button[disabled]{opacity:.6;cursor:default}' +
    '.rlf .note{font-size:12px;color:#6b7785;margin-top:12px;line-height:1.7}' +
    '.rlf .err{color:#c0392b;font-size:14px;margin-top:12px}' +
    '.rlf .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}' +
    '.rlf-done{border:1px solid #b7e1c1;background:#f1faf3;border-radius:12px;padding:20px;max-width:560px;line-height:1.8}' +
    '.rl-cta{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;border:1px solid #cfe0f5;background:#f3f8ff;border-radius:12px;padding:14px 18px;margin:18px 0 22px}' +
    '.rl-cta p{margin:0;font-weight:700;color:#1F3A5F}' +
    '.rl-cta a{display:inline-block;padding:10px 16px;background:#007AFF;color:#fff;border-radius:8px;font-weight:700;text-decoration:none}';
  var st = document.createElement('style');
  st.textContent = css;
  document.head.appendChild(st);

  function esc(t) {
    return String(t).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function build(box) {
    var type = box.getAttribute('data-rl-form') === 'pdf' ? 'pdf' : 'mailmag';
    var pdf = type === 'pdf';
    var html =
      '<form class="rlf" novalidate>' +
      '<input type="hidden" name="type" value="' + type + '">' +
      '<div class="hp" aria-hidden="true"><label>ウェブサイト<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>' +
      '<label for="rlf-email-' + type + '">メールアドレス<span class="req">必須</span></label>' +
      '<input id="rlf-email-' + type + '" type="email" name="email" autocomplete="email" required>' +
      '<label for="rlf-company-' + type + '">会社・団体名' + (pdf ? '<span class="req">必須</span>' : '<span class="opt">任意</span>') + '</label>' +
      '<input id="rlf-company-' + type + '" type="text" name="company" autocomplete="organization"' + (pdf ? ' required' : '') + '>' +
      '<label for="rlf-name-' + type + '">お名前' + (pdf ? '<span class="req">必須</span>' : '<span class="opt">任意</span>') + '</label>' +
      '<input id="rlf-name-' + type + '" type="text" name="name" autocomplete="name"' + (pdf ? ' required' : '') + '>' +
      (pdf ? '<label class="chk"><input type="checkbox" name="news" value="1" checked><span>「毎日ざっくりニュース」をメールで受け取る（平日の朝7時）</span></label>' : '') +
      '<button type="submit">' + (pdf ? '登録してPDFを受け取る' : 'メールマガジンに登録する') + '</button>' +
      '<p class="note">' + (pdf ? 'PDFのダウンロードリンクは、ご登録のメールアドレスにお送りします。' : '平日の朝7時に「毎日ざっくりニュース」をお届けします。') +
      'メールの末尾のリンクから、いつでも配信を止められます。入力いただいた情報は<a href="/privacy/">プライバシーポリシー</a>に従って扱います。</p>' +
      '<p class="err" role="alert" hidden></p>' +
      '</form>';
    box.innerHTML = html;
    var form = box.querySelector('form');
    var err = form.querySelector('.err');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      err.hidden = true;
      var email = form.email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        err.textContent = 'メールアドレスを正しく入力してください。';
        err.hidden = false;
        return;
      }
      if (pdf && (!form.company.value.trim() || !form.name.value.trim())) {
        err.textContent = '会社・団体名とお名前を入力してください。';
        err.hidden = false;
        return;
      }
      var btn = form.querySelector('button');
      btn.disabled = true;
      btn.textContent = '送信しています…';
      fetch(ENDPOINT, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (j) {
          if (j.ok) {
            box.innerHTML = '<div class="rlf-done"><b>ご登録ありがとうございます</b><p>' + esc(j.message) + '</p>' +
              (pdf ? '' : '<p><a href="/robotaxi-genzaichi-2026-10.pdf" target="_blank" rel="noopener">「ロボタクシーの現在地 2026年10月版」（PDF・32ページ）をダウンロードする</a></p>') +
              '</div>';
          } else {
            err.textContent = j.message || '送信できませんでした。';
            err.hidden = false;
            btn.disabled = false;
            btn.textContent = pdf ? '登録してPDFを受け取る' : 'メールマガジンに登録する';
          }
        })
        .catch(function () {
          err.textContent = '通信できませんでした。時間をおいてもう一度お試しください。';
          err.hidden = false;
          btn.disabled = false;
          btn.textContent = pdf ? '登録してPDFを受け取る' : 'メールマガジンに登録する';
        });
    });
  }

  function init() {
    var boxes = document.querySelectorAll('[data-rl-form]');
    for (var i = 0; i < boxes.length; i++) build(boxes[i]);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
