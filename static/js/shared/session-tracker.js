/**
 * session-tracker.js
 *
 * Rastreia automaticamente o tempo que o usuario permanece em uma pagina de conteudo.
 * Uso: incluir o script com data-attributes no elemento:
 *
 *   <script src="..." data-content-type="documento" data-content-id="42" data-content-title="Titulo do documento"></script>
 *
 * Ou inicializar manualmente: DocControlTracker.init({ contentType, contentId, contentTitle })
 */
(function () {
  "use strict";

  var API_START      = "/api/sessoes/iniciar/";
  var API_BASE       = "/api/sessoes/";
  var HEARTBEAT_INTERVAL = 30000; // 30 segundos

  var sessionId        = null;
  var heartbeatTimer   = null;
  var isVisible        = true;
  var isStarted        = false;
  var contentType      = null;
  var contentId        = null;
  var contentTitle     = null;

  function getCsrf() {
    var match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : "";
  }

  function jsonPost(url, payload) {
    return fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCsrf(),
      },
      body: payload ? JSON.stringify(payload) : undefined,
      keepalive: true,
      credentials: "same-origin",
    });
  }

  function formPost(url, data) {
    // Usado para beforeunload via sendBeacon (FormData aceita sem headers especiais)
    var form = new FormData();
    form.append("csrfmiddlewaretoken", getCsrf());
    if (data) {
      Object.keys(data).forEach(function (key) {
        form.append(key, data[key]);
      });
    }
    return navigator.sendBeacon(url, form);
  }

  function startSession() {
    if (isStarted) return;
    jsonPost(API_START, {
      content_type: contentType,
      content_id: contentId,
      content_title: contentTitle,
    })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (data.session_id) {
          sessionId = data.session_id;
          isStarted = true;
          scheduleHeartbeat();
        }
      })
      .catch(function () {});
  }

  function sendHeartbeat() {
    if (!sessionId || !isVisible) return;
    jsonPost(API_BASE + sessionId + "/heartbeat/").catch(function () {});
  }

  function endSession() {
    if (!sessionId) return;
    var url = API_BASE + sessionId + "/encerrar/";
    var payload = { ended_at: new Date().toISOString() };
    // Tenta fetch com keepalive primeiro (funciona na maioria dos navegadores modernos)
    jsonPost(url, payload).catch(function () {});
    // Fallback via sendBeacon para garantir entrega no fechamento da aba
    formPost(url, { ended_at: new Date().toISOString() });
    sessionId = null;
  }

  function scheduleHeartbeat() {
    clearHeartbeat();
    heartbeatTimer = setInterval(sendHeartbeat, HEARTBEAT_INTERVAL);
  }

  function clearHeartbeat() {
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer);
      heartbeatTimer = null;
    }
  }

  // Page Visibility API: pausa o heartbeat quando a aba perde o foco
  document.addEventListener("visibilitychange", function () {
    isVisible = document.visibilityState === "visible";
    if (isVisible) {
      scheduleHeartbeat();
    } else {
      clearHeartbeat();
    }
  });

  // Encerra a sessao ao sair da pagina
  window.addEventListener("beforeunload", function () {
    clearHeartbeat();
    endSession();
  });

  // Inicializa o rastreamento
  function init(options) {
    contentType  = options.contentType;
    contentId    = options.contentId;
    contentTitle = options.contentTitle;
    if (!contentType || !contentId) return;
    startSession();
  }

  // Auto-inicializacao via data-attributes no proprio script tag
  (function autoInit() {
    var scripts = document.querySelectorAll("script[data-content-type]");
    var script = scripts[scripts.length - 1];
    if (script) {
      init({
        contentType:  script.getAttribute("data-content-type"),
        contentId:    script.getAttribute("data-content-id"),
        contentTitle: script.getAttribute("data-content-title") || "",
      });
    }
  })();

  // API publica para inicializacao manual
  window.DocControlTracker = { init: init };
})();
