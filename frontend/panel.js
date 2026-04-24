/**
 * ESPHome Remote Manager - Home Assistant Sidebar Panel
 * 
 * Provides a full management UI embedded in HA sidebar,
 * similar to Music Assistant panel.
 */
class ESPHomeRemotePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._managerUrl = '';
    this._iframe = null;
  }

  setConfig(config) {
    this._managerUrl = config.manager_url || '';
    this._render();
  }

  connectedCallback() {
    this._render();
  }

  _render() {
    const style = document.createElement('style');
    style.textContent = `
      :host {
        display: block;
        height: 100%;
        width: 100%;
      }
      .container {
        display: flex;
        flex-direction: column;
        height: 100%;
        width: 100%;
        position: relative;
      }
      .header {
        display: flex;
        align-items: center;
        padding: 12px 16px;
        background: var(--primary-background-color, #fafafa);
        border-bottom: 1px solid var(--divider-color, #e0e0e0);
        gap: 12px;
      }
      .header h2 {
        margin: 0;
        font-size: 18px;
        font-weight: 500;
        color: var(--primary-text-color);
      }
      .header .badge {
        background: var(--primary-color, #2196f3);
        color: white;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
      }
      .iframe-container {
        flex: 1;
        position: relative;
        overflow: hidden;
      }
      iframe {
        width: 100%;
        height: 100%;
        border: none;
        position: absolute;
        top: 0;
        left: 0;
      }
      .placeholder {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100%;
        color: var(--secondary-text-color);
        gap: 16px;
        text-align: center;
        padding: 32px;
      }
      .placeholder ha-icon {
        --mdi-icon-size: 64px;
        color: var(--disabled-text-color);
      }
      .placeholder h3 {
        margin: 0;
        font-size: 20px;
      }
      .placeholder p {
        margin: 0;
        max-width: 400px;
        line-height: 1.5;
      }
      .setup-btn {
        background: var(--primary-color, #2196f3);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 8px;
        font-size: 14px;
        cursor: pointer;
        transition: background 0.2s;
      }
      .setup-btn:hover {
        filter: brightness(1.1);
      }
      .refresh-btn {
        background: none;
        border: 1px solid var(--divider-color);
        color: var(--primary-text-color);
        padding: 6px 12px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 13px;
        display: flex;
        align-items: center;
        gap: 4px;
      }
      .refresh-btn:hover {
        background: var(--secondary-background-color);
      }
      .loading {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        color: var(--secondary-text-color);
      }
    `;

    const container = document.createElement('div');
    container.className = 'container';

    // Header
    const header = document.createElement('div');
    header.className = 'header';
    header.innerHTML = `
      <ha-icon icon="mdi:chip"></ha-icon>
      <h2>ESPHome Manager</h2>
      <span class="refresh-btn" id="refresh-btn">
        <ha-icon icon="mdi:refresh" style="--mdi-icon-size: 16px;"></ha-icon>
        Refresh
      </span>
    `;
    container.appendChild(header);

    // Iframe or placeholder
    const iframeContainer = document.createElement('div');
    iframeContainer.className = 'iframe-container';

    if (this._managerUrl) {
      const iframe = document.createElement('iframe');
      iframe.src = this._managerUrl;
      iframe.title = 'ESPHome Remote Manager';
      iframe.allow = 'clipboard-write';
      this._iframe = iframe;
      iframeContainer.appendChild(iframe);
    } else {
      const placeholder = document.createElement('div');
      placeholder.className = 'placeholder';
      placeholder.innerHTML = `
        <ha-icon icon="mdi:chip"></ha-icon>
        <h3>ESPHome Remote Manager</h3>
        <p>Configure your ESPHome Remote Manager URL in the integration settings to see your devices here.</p>
        <p>Go to Settings → Devices & Services → ESPHome Remote Manager → Configure</p>
      `;
      iframeContainer.appendChild(placeholder);
    }

    container.appendChild(iframeContainer);
    this.shadowRoot.innerHTML = '';
    this.shadowRoot.appendChild(style);
    this.shadowRoot.appendChild(container);

    // Refresh button
    const refreshBtn = this.shadowRoot.getElementById('refresh-btn');
    if (refreshBtn) {
      refreshBtn.addEventListener('click', () => {
        if (this._iframe) {
          this._iframe.src = this._managerUrl;
        }
      });
    }
  }
}

// Register as custom panel
customElements.define('esphome-remote-panel', ESPHomeRemotePanel);

// Register panel with HA
window.customPanel = window.customPanel || {};
window.customPanel['esphome_remote'] = ESPHomeRemotePanel;