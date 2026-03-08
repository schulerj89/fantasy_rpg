import './style.css'

type AssetManifest = {
  [key: string]: string
}

const fallbackAssets: AssetManifest = {
  titleLogo: '',
  titleBackdrop: '',
  heroIdle1: '',
  heroIdle2: '',
  heroAttack: '',
  slimeIdle1: '',
  slimeIdle2: '',
  slash: '',
}

const root = document.querySelector<HTMLDivElement>('#app')

if (!root) {
  throw new Error('App root not found')
}

const appRoot: HTMLDivElement = root

const clamp = (value: number, min: number, max: number) => Math.min(Math.max(value, min), max)

async function loadManifest(): Promise<AssetManifest> {
  try {
    const response = await fetch('/generated/manifest.json', { cache: 'no-store' })

    if (!response.ok) {
      return fallbackAssets
    }

    const data = (await response.json()) as AssetManifest
    return { ...fallbackAssets, ...data }
  } catch {
    return fallbackAssets
  }
}

function render(assets: AssetManifest) {
  appRoot.innerHTML = `
    <main class="shell">
      <section class="panel title-panel">
        <div class="title-backdrop ${assets.titleBackdrop ? 'has-art' : ''}" style="${assets.titleBackdrop ? `--title-backdrop:url('${assets.titleBackdrop}')` : ''}">
          <div class="overlay"></div>
          <div class="title-copy">
            <p class="eyebrow">Prototype build</p>
            <div class="logo-frame ${assets.titleLogo ? 'has-art' : ''}" style="${assets.titleLogo ? `--title-logo:url('${assets.titleLogo}')` : ''}">
              ${assets.titleLogo ? '' : '<span>Fantasy RPG</span>'}
            </div>
            <h1>Legible first, flashy second</h1>
            <p class="lead">
              A lightweight browser MVP with a local GPT image pipeline, prompt docs, and a fight scene that
              degrades cleanly when generated art is missing.
            </p>
            <div class="menu">
              <button class="menu-button primary">New Adventure</button>
              <button class="menu-button">Continue</button>
              <button class="menu-button">Asset Lab</button>
            </div>
          </div>
        </div>
      </section>

      <section class="panel battle-panel">
        <div class="battle-header">
          <div>
            <p class="eyebrow">Debug Encounter</p>
            <h2>Slime on the Old Road</h2>
          </div>
          <label class="debug-control">
            Hero HP
            <input id="hp-slider" type="range" min="18" max="72" value="58" />
            <span id="hp-value">58</span>
          </label>
        </div>

        <div class="battlefield">
          <div class="arena-grid"></div>
          <div class="status-card player">
            <span class="name">Arden</span>
            <span class="meta">Lv. 4 Warden</span>
            <div class="bar"><span id="hero-bar" style="width: 80.5%"></span></div>
          </div>
          <div class="status-card enemy">
            <span class="name">Mire Slime</span>
            <span class="meta">HP 34 / 34</span>
            <div class="bar enemy-bar"><span style="width: 100%"></span></div>
          </div>

          <div class="combatant hero">
            <div class="sprite hero-idle hero-idle-1 ${assets.heroIdle1 ? 'has-art' : ''}" style="${assets.heroIdle1 ? `--sprite:url('${assets.heroIdle1}')` : ''}"></div>
            <div class="sprite hero-idle hero-idle-2 ${assets.heroIdle2 ? 'has-art' : ''}" style="${assets.heroIdle2 ? `--sprite:url('${assets.heroIdle2}')` : ''}"></div>
            <div class="sprite hero-attack ${assets.heroAttack ? 'has-art' : ''}" style="${assets.heroAttack ? `--sprite:url('${assets.heroAttack}')` : ''}"></div>
            <div class="sprite slash ${assets.slash ? 'has-art' : ''}" style="${assets.slash ? `--sprite:url('${assets.slash}')` : ''}"></div>
          </div>

          <div class="combatant slime">
            <div class="sprite slime-idle slime-idle-1 ${assets.slimeIdle1 ? 'has-art' : ''}" style="${assets.slimeIdle1 ? `--sprite:url('${assets.slimeIdle1}')` : ''}"></div>
            <div class="sprite slime-idle slime-idle-2 ${assets.slimeIdle2 ? 'has-art' : ''}" style="${assets.slimeIdle2 ? `--sprite:url('${assets.slimeIdle2}')` : ''}"></div>
          </div>

          <div class="command-box">
            <div class="command-header">
              <span>Turn 03</span>
              <span>AP 02</span>
            </div>
            <div class="commands">
              <button class="command selected">Attack</button>
              <button class="command">Guard</button>
              <button class="command">Skill</button>
              <button class="command">Item</button>
            </div>
            <p class="debug-note">
              Local generated assets load from <code>public/generated</code>. If that manifest is absent, the scene
              stays playable with CSS placeholder sprites.
            </p>
          </div>
        </div>
      </section>
    </main>
  `

  const slider = document.querySelector<HTMLInputElement>('#hp-slider')
  const hpValue = document.querySelector<HTMLSpanElement>('#hp-value')
  const heroBar = document.querySelector<HTMLSpanElement>('#hero-bar')

  slider?.addEventListener('input', (event) => {
    const value = Number((event.target as HTMLInputElement).value)
    const percent = clamp((value / 72) * 100, 0, 100)

    if (hpValue) {
      hpValue.textContent = String(value)
    }

    if (heroBar) {
      heroBar.style.width = `${percent}%`
    }
  })
}

loadManifest().then(render)
