import { AnnotationMode, getDocument, GlobalWorkerOptions, type PDFDocumentLoadingTask, type PDFDocumentProxy } from 'pdfjs-dist';
import { EventBus, LinkTarget, PDFFindController, PDFLinkService, PDFViewer } from 'pdfjs-dist/web/pdf_viewer.mjs';
import workerSrc from 'pdfjs-dist/build/pdf.worker.min.mjs?url';
import 'pdfjs-dist/web/pdf_viewer.css';

GlobalWorkerOptions.workerSrc = workerSrc;

const ASSETS = '/pdfjs/';
const THUMB_W = 112;
const THUMBS_KEPT = 60;
const PRINT_SCALE = 150 / 72;
const MIN_SCALE = 0.25;
const MAX_SCALE = 8;

export interface OutlineNode { title: string; dest: unknown; url: string | null; items: OutlineNode[] }

export interface ViewHooks {
  page(page: number, count: number): void;
  scale(value: string, scale: number): void;
  find(current: number, total: number, state: number): void;
  progress(fraction: number | null): void;
  outline(nodes: OutlineNode[]): void;
  link(url: string, event: MouseEvent): boolean;
}

export interface Spot { page: number; scale: string }

export class PdfView {
  private readonly bus = new EventBus();
  private readonly links: PDFLinkService;
  private readonly finder: PDFFindController;
  private readonly viewer: PDFViewer;
  private task: PDFDocumentLoadingTask | null = null;
  private doc: PDFDocumentProxy | null = null;
  private openToken = 0;
  private thumbsHost: HTMLElement | null = null;
  private thumbsSeen: IntersectionObserver | null = null;
  private thumbQueue: number[] = [];
  private thumbBusy = false;
  private thumbsDrawn: number[] = [];
  private query = '';

  constructor(private readonly scroll: HTMLDivElement, private readonly hooks: ViewHooks) {
    this.links = new PDFLinkService({ eventBus: this.bus, externalLinkTarget: LinkTarget.BLANK, externalLinkRel: 'noopener noreferrer nofollow' });
    this.finder = new PDFFindController({ eventBus: this.bus, linkService: this.links });
    this.viewer = new PDFViewer({
      container: scroll,
      viewer: scroll.firstElementChild as HTMLDivElement,
      eventBus: this.bus,
      linkService: this.links,
      findController: this.finder,
      removePageBorders: true,
      annotationMode: AnnotationMode.ENABLE,
      enableAutoLinking: true,
      supportsPinchToZoom: true,
      imagesRightClickMinSize: -1,
    });
    this.links.setViewer(this.viewer);
    this.bus.on('pagechanging', (e: { pageNumber: number }) => { this.hooks.page(e.pageNumber, this.viewer.pagesCount); this.markThumb(e.pageNumber); });
    this.bus.on('scalechanging', (e: { scale: number; presetValue?: string }) => this.hooks.scale(e.presetValue ?? String(e.scale), e.scale));
    this.bus.on('updatefindmatchescount', (e: { matchesCount: { current: number; total: number } }) => this.hooks.find(e.matchesCount.current, e.matchesCount.total, -1));
    this.bus.on('updatefindcontrolstate', (e: { state: number; matchesCount: { current: number; total: number } }) => this.hooks.find(e.matchesCount?.current ?? 0, e.matchesCount?.total ?? 0, e.state));
    scroll.addEventListener('wheel', (e) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      if (!this.doc) return;
      const factor = Math.exp(-e.deltaY / (e.deltaMode === 1 ? 6 : 120));
      const next = this.viewer.currentScale * factor;
      if ((next < MIN_SCALE && factor < 1) || (next > MAX_SCALE && factor > 1)) return;
      this.viewer.updateScale({ drawingDelay: 300, scaleFactor: factor, origin: [e.clientX, e.clientY] });
    }, { passive: false });
    let width = 0;
    let frame = 0;
    new ResizeObserver(() => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const w = scroll.clientWidth;
        if (!this.doc || !w || w === width) { width = w || width; return; }
        width = w;
        const value = this.viewer.currentScaleValue;
        if (value && Number.isNaN(Number(value))) this.viewer.currentScaleValue = value;
      });
    }).observe(scroll);
    scroll.addEventListener('click', (e) => {
      const a = (e.target as Element | null)?.closest?.('a[href]') as HTMLAnchorElement | null;
      if (!a || !scroll.contains(a)) return;
      const href = a.getAttribute('href') ?? '';
      if (!/^(https?:|mailto:)/i.test(href)) return;
      if (this.hooks.link(a.href, e)) e.preventDefault();
    });
  }

  get pages(): number { return this.doc ? this.viewer.pagesCount : 0; }
  get page(): number { return this.viewer.currentPageNumber; }
  get scaleValue(): string { return this.viewer.currentScaleValue; }
  get loaded(): boolean { return this.doc !== null; }

  async open(url: string, headers: Record<string, string>, spot: Spot | null): Promise<void> {
    const token = ++this.openToken;
    this.close();
    const task = getDocument({
      url,
      httpHeaders: headers,
      cMapUrl: `${ASSETS}cmaps/`,
      cMapPacked: true,
      standardFontDataUrl: `${ASSETS}standard_fonts/`,
      wasmUrl: `${ASSETS}wasm/`,
      iccUrl: `${ASSETS}iccs/`,
      enableXfa: false,
    });
    this.task = task;
    task.onProgress = ({ loaded, total }: { loaded: number; total: number }) => { if (token === this.openToken) this.hooks.progress(total ? loaded / total : null); };
    const doc = await task.promise;
    if (token !== this.openToken) { void task.destroy(); throw new Error('superseded'); }
    this.doc = doc;
    const ready = new Promise<void>((resolve) => {
      const done = (): void => { this.bus.off('pagesinit', done); resolve(); };
      this.bus.on('pagesinit', done);
    });
    this.viewer.setDocument(doc);
    this.links.setDocument(doc, null);
    await ready;
    if (token !== this.openToken) throw new Error('superseded');
    this.viewer.currentScaleValue = spot?.scale || 'page-width';
    const page = spot && spot.page <= doc.numPages ? spot.page : 1;
    if (page > 1) this.viewer.currentPageNumber = page;
    else this.hooks.page(1, doc.numPages);
    void doc.getOutline().then((raw) => { if (token === this.openToken) this.hooks.outline(toNodes(raw ?? [])); }, () => this.hooks.outline([]));
  }

  close(): void {
    this.stopThumbs();
    this.finder.setDocument?.(null as unknown as PDFDocumentProxy);
    if (this.doc || this.task) {
      this.viewer.setDocument(null as unknown as PDFDocumentProxy);
      this.links.setDocument(null, null);
    }
    const task = this.task;
    this.task = null;
    this.doc = null;
    if (task) void task.destroy();
  }

  goto(page: number): void {
    if (!this.doc) return;
    this.viewer.currentPageNumber = Math.max(1, Math.min(this.viewer.pagesCount, Math.round(page)));
  }

  step(delta: number): void {
    if (!this.doc) return;
    if (delta > 0) this.viewer.nextPage(); else this.viewer.previousPage();
  }

  setScale(value: string): void {
    if (!this.doc) return;
    this.viewer.currentScaleValue = value;
  }

  zoom(dir: 1 | -1): void {
    if (!this.doc) return;
    if (dir > 0) this.viewer.increaseScale(); else this.viewer.decreaseScale();
  }

  goDest(dest: unknown): void {
    if (this.doc && dest) void this.links.goToDestination(dest as string);
  }

  find(query: string, previous = false): void {
    const again = query === this.query && query !== '';
    this.query = query;
    this.bus.dispatch('find', { source: this, type: again ? 'again' : '', query, caseSensitive: false, entireWord: false, highlightAll: true, findPrevious: previous, matchDiacritics: false });
  }

  findClose(): void {
    this.query = '';
    this.bus.dispatch('findbarclose', { source: this });
  }

  async data(): Promise<Uint8Array | null> {
    return this.doc ? this.doc.getData() : null;
  }

  async print(onStep: (done: number, total: number) => void): Promise<HTMLElement | null> {
    const doc = this.doc;
    if (!doc) return null;
    const root = document.createElement('div');
    root.className = 'fc-rd-print';
    const urls: string[] = [];
    for (let n = 1; n <= doc.numPages; n++) {
      const page = await doc.getPage(n);
      const vp = page.getViewport({ scale: PRINT_SCALE });
      const canvas = document.createElement('canvas');
      canvas.width = Math.floor(vp.width);
      canvas.height = Math.floor(vp.height);
      await page.render({ canvas, viewport: vp, intent: 'print', annotationMode: AnnotationMode.ENABLE_STORAGE }).promise;
      const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/png'));
      canvas.width = 0;
      canvas.height = 0;
      page.cleanup();
      if (!blob) continue;
      const url = URL.createObjectURL(blob);
      urls.push(url);
      const img = document.createElement('img');
      img.src = url;
      img.alt = '';
      root.append(img);
      onStep(n, doc.numPages);
      if (doc !== this.doc) { for (const u of urls) URL.revokeObjectURL(u); return null; }
    }
    root.dataset.urls = urls.join(' ');
    return root;
  }

  thumbs(host: HTMLElement, onPick: (page: number) => void): void {
    const doc = this.doc;
    this.stopThumbs();
    this.thumbsHost = host;
    if (!doc) { host.replaceChildren(); return; }
    void doc.getPage(1).then((first) => {
      if (doc !== this.doc) return;
      const vp = first.getViewport({ scale: 1 });
      host.style.setProperty('--fc-rd-thumb-ratio', `${vp.width} / ${vp.height}`);
      const frag = document.createDocumentFragment();
      for (let n = 1; n <= doc.numPages; n++) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'fc-rd-thumb';
        b.dataset.page = String(n);
        b.setAttribute('aria-label', `Page ${n}`);
        b.innerHTML = `<span class="fc-rd-thumb-box"><canvas></canvas></span><span class="fc-rd-thumb-n">${n}</span>`;
        frag.append(b);
      }
      host.replaceChildren(frag);
      host.onclick = (e) => {
        const b = (e.target as Element).closest<HTMLElement>('.fc-rd-thumb');
        if (b?.dataset.page) onPick(Number(b.dataset.page));
      };
      this.thumbsSeen = new IntersectionObserver((entries) => {
        for (const en of entries) {
          if (!en.isIntersecting) continue;
          const n = Number((en.target as HTMLElement).dataset.page);
          if (!(en.target as HTMLElement).dataset.drawn && !this.thumbQueue.includes(n)) this.thumbQueue.push(n);
        }
        void this.pumpThumbs(doc);
      }, { root: host, rootMargin: '300px 0px' });
      for (const b of host.children) this.thumbsSeen.observe(b);
      this.markThumb(this.viewer.currentPageNumber || 1);
    });
  }

  private stopThumbs(): void {
    this.thumbsSeen?.disconnect();
    this.thumbsSeen = null;
    this.thumbQueue = [];
    this.thumbsDrawn = [];
    if (this.thumbsHost) this.thumbsHost.onclick = null;
  }

  private async pumpThumbs(doc: PDFDocumentProxy): Promise<void> {
    if (this.thumbBusy) return;
    this.thumbBusy = true;
    try {
      while (this.thumbQueue.length && doc === this.doc && this.thumbsHost) {
        const n = this.thumbQueue.shift() as number;
        const b = this.thumbsHost.children[n - 1] as HTMLElement | undefined;
        if (!b || b.dataset.drawn) continue;
        const canvas = b.querySelector('canvas');
        if (!canvas) continue;
        const page = await doc.getPage(n);
        const base = page.getViewport({ scale: 1 });
        const ratio = Math.min(2, window.devicePixelRatio || 1);
        const vp = page.getViewport({ scale: (THUMB_W / base.width) * ratio });
        const off = document.createElement('canvas');
        off.width = Math.floor(vp.width);
        off.height = Math.floor(vp.height);
        await page.render({ canvas: off, viewport: vp, annotationMode: AnnotationMode.DISABLE }).promise;
        page.cleanup();
        if (doc !== this.doc) return;
        canvas.width = off.width;
        canvas.height = off.height;
        canvas.getContext('2d')?.drawImage(off, 0, 0);
        off.width = 0;
        off.height = 0;
        b.dataset.drawn = '1';
        this.thumbsDrawn.push(n);
        while (this.thumbsDrawn.length > THUMBS_KEPT) {
          const old = this.thumbsDrawn.shift() as number;
          const ob = this.thumbsHost.children[old - 1] as HTMLElement | undefined;
          const oc = ob?.querySelector('canvas');
          if (ob && oc) { delete ob.dataset.drawn; oc.width = 0; oc.height = 0; }
        }
      }
    } finally {
      this.thumbBusy = false;
    }
  }

  private markThumb(page: number): void {
    const host = this.thumbsHost;
    if (!host) return;
    host.querySelector('.fc-rd-thumb.is-on')?.classList.remove('is-on');
    const b = host.children[page - 1] as HTMLElement | undefined;
    if (!b) return;
    b.classList.add('is-on');
    if (host.offsetParent !== null) {
      const top = b.offsetTop - host.offsetTop;
      if (top < host.scrollTop || top + b.offsetHeight > host.scrollTop + host.clientHeight) host.scrollTop = Math.max(0, top - host.clientHeight / 3);
    }
  }
}

interface RawOutline { title: string; dest: unknown; url: string | null; items: RawOutline[] }

function toNodes(raw: RawOutline[]): OutlineNode[] {
  return raw.map((r) => ({ title: r.title, dest: r.dest, url: r.url ?? null, items: toNodes(r.items ?? []) }));
}
