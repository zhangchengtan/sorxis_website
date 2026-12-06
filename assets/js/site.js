// 析源智数官网：导航菜单、首屏简报演示、预约表单
(function () {
  'use strict';

  // 窄屏菜单
  var toggle = document.querySelector('.nav__toggle');
  var menu = document.getElementById('navMenu');
  if (toggle && menu) {
    toggle.addEventListener('click', function () {
      var open = menu.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(open));
      toggle.textContent = open ? '收起' : '菜单';
    });
    menu.addEventListener('click', function (e) {
      if (e.target.closest('a') && menu.classList.contains('is-open')) {
        menu.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.textContent = '菜单';
      }
    });
  }

  // 「它是这样问你的」演示：每件事点一下，就像在手机上拍板或确认
  var asks = Array.prototype.slice.call(document.querySelectorAll('.ask'));
  var askSum = document.getElementById('askSum');

  function updateSum() {
    if (!askSum) return;
    var left = asks.filter(function (a) { return !a.classList.contains('is-settled'); }).length;
    askSum.textContent = left ? 'CorpBuddy 等你定 ' + left + ' 件。' : '等你定的都定了，CorpBuddy 照办。';
  }

  asks.forEach(function (item) {
    var btns = item.querySelector('.ask__btns');
    var result = item.querySelector('.ask__result');
    var state = item.querySelector('.ask__state');
    var original = state.textContent;

    function reset() {
      item.classList.remove('is-settled');
      state.textContent = original;
      btns.hidden = false;
      result.hidden = true;
      result.textContent = '';
      updateSum();
      var first = btns.querySelector('button');
      if (first) first.focus();
    }

    btns.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-reply]');
      if (!b) return;
      item.classList.add('is-settled');
      state.textContent = '定好了';
      btns.hidden = true;
      result.textContent = b.getAttribute('data-reply');
      var undo = document.createElement('button');
      undo.type = 'button';
      undo.textContent = '重新选';
      undo.addEventListener('click', reset);
      result.appendChild(undo);
      result.hidden = false;
      updateSum();
      undo.focus();
    });
  });

  // 预约表单。没有配置提交地址时，不假装提交成功，告诉对方怎么联系。
  // data-kind="application" 的是 CorpBuddy 的试用申请：交到系统后台域名下的开通申请，地址取 config.js 的 trialApplications；
  // 公司名称必填，选的那件事并进需求说明
  var form = document.getElementById('leadForm');
  if (form) {
    var phone = document.getElementById('fPhone');
    var phoneErr = document.getElementById('fPhoneErr');
    var name = document.getElementById('fName');
    var company = document.getElementById('fCompany');
    var msg = document.getElementById('formMsg');
    var application = form.getAttribute('data-kind') === 'application';
    var config = window.SORXIS_CONFIG || {};
    var endpoint = (application ? config.trialApplications : form.getAttribute('data-endpoint')) || '';
    var submitText = form.querySelector('button[type="submit"]').textContent;

    phone.addEventListener('input', function () {
      if (phone.classList.contains('is-bad') && phone.validity.valid) {
        phone.classList.remove('is-bad');
        phoneErr.hidden = true;
      }
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      msg.textContent = '';
      if (!name.value.trim()) {
        msg.textContent = '请填一下怎么称呼你。';
        name.focus();
        return;
      }
      if (!phone.validity.valid) {
        phone.classList.add('is-bad');
        phoneErr.hidden = false;
        phone.focus();
        return;
      }
      if (company.required && !company.value.trim()) {
        msg.textContent = '请填一下公司名称。';
        company.focus();
        return;
      }
      var data = {};
      new FormData(form).forEach(function (v, k) { data[k] = v; });
      if (application) {
        data.note = [data.topic, data.note].filter(function (v) { return v && v.trim(); }).join('；');
        delete data.topic;
      } else {
        data.page = location.pathname;
      }

      var fallback = '也可以扫这一栏里的微信客服二维码直接咨询，或写信到 <a href="mailto:xy@sorxis.com">xy@sorxis.com</a>。';
      if (!endpoint) {
        msg.innerHTML = '在线预约还没开通。' + fallback;
        return;
      }
      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      btn.textContent = '正在提交';
      fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      }).then(function (r) {
        if (r.ok) {
          form.reset();
          msg.textContent = application ? '已提交申请，我们 1 个工作日内联系你开通试用。' : '已提交预约，我们 1 个工作日内联系你。';
          return;
        }
        if (r.status === 429 || r.status === 503) {
          msg.innerHTML = '提交得太频繁了，请过几分钟再试。' + fallback;
          return;
        }
        return r.json().then(function (j) {
          var detail = j && (j.detail || j);
          msg.textContent = (detail && detail.message) || '没有提交上去，请稍后再试。';
        }, function () {
          throw new Error(String(r.status));
        });
      }).catch(function () {
        msg.innerHTML = '没有提交上去，请检查网络后再试。' + fallback;
      }).finally(function () {
        btn.disabled = false;
        btn.textContent = submitText;
      });
    });
  }
})();
