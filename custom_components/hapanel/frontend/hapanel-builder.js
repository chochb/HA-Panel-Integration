// node_modules/@lit/reactive-element/css-tag.js
var e = globalThis, t = e.ShadowRoot && (e.ShadyCSS === void 0 || e.ShadyCSS.nativeShadow) && "adoptedStyleSheets" in Document.prototype && "replace" in CSSStyleSheet.prototype, n = Symbol(), r = /* @__PURE__ */ new WeakMap(), i = class {
	constructor(e, t, r) {
		if (this._$cssResult$ = !0, r !== n) throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");
		this.cssText = e, this.t = t;
	}
	get styleSheet() {
		let e = this.o, n = this.t;
		if (t && e === void 0) {
			let t = n !== void 0 && n.length === 1;
			t && (e = r.get(n)), e === void 0 && ((this.o = e = new CSSStyleSheet()).replaceSync(this.cssText), t && r.set(n, e));
		}
		return e;
	}
	toString() {
		return this.cssText;
	}
}, a = (e) => new i(typeof e == "string" ? e : e + "", void 0, n), o = (e, ...t) => new i(e.length === 1 ? e[0] : t.reduce((t, n, r) => t + ((e) => {
	if (!0 === e._$cssResult$) return e.cssText;
	if (typeof e == "number") return e;
	throw Error("Value passed to 'css' function must be a 'css' function result: " + e + ". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.");
})(n) + e[r + 1], e[0]), e, n), s = (n, r) => {
	if (t) n.adoptedStyleSheets = r.map((e) => e instanceof CSSStyleSheet ? e : e.styleSheet);
	else for (let t of r) {
		let r = document.createElement("style"), i = e.litNonce;
		i !== void 0 && r.setAttribute("nonce", i), r.textContent = t.cssText, n.appendChild(r);
	}
}, c = t ? (e) => e : (e) => e instanceof CSSStyleSheet ? ((e) => {
	let t = "";
	for (let n of e.cssRules) t += n.cssText;
	return a(t);
})(e) : e, { is: l, defineProperty: u, getOwnPropertyDescriptor: d, getOwnPropertyNames: f, getOwnPropertySymbols: p, getPrototypeOf: m } = Object, h = globalThis, ee = h.trustedTypes, te = ee ? ee.emptyScript : "", ne = h.reactiveElementPolyfillSupport, g = (e, t) => e, _ = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? te : null;
				break;
			case Object:
			case Array: e = e == null ? e : JSON.stringify(e);
		}
		return e;
	},
	fromAttribute(e, t) {
		let n = e;
		switch (t) {
			case Boolean:
				n = e !== null;
				break;
			case Number:
				n = e === null ? null : Number(e);
				break;
			case Object:
			case Array: try {
				n = JSON.parse(e);
			} catch {
				n = null;
			}
		}
		return n;
	}
}, v = (e, t) => !l(e, t), y = {
	attribute: !0,
	type: String,
	converter: _,
	reflect: !1,
	useDefault: !1,
	hasChanged: v
};
Symbol.metadata ??= Symbol("metadata"), h.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var b = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = y) {
		if (t.state && (t.attribute = !1), this._$Ei(), this.prototype.hasOwnProperty(e) && ((t = Object.create(t)).wrapped = !0), this.elementProperties.set(e, t), !t.noAccessor) {
			let n = Symbol(), r = this.getPropertyDescriptor(e, n, t);
			r !== void 0 && u(this.prototype, e, r);
		}
	}
	static getPropertyDescriptor(e, t, n) {
		let { get: r, set: i } = d(this.prototype, e) ?? {
			get() {
				return this[t];
			},
			set(e) {
				this[t] = e;
			}
		};
		return {
			get: r,
			set(t) {
				let a = r?.call(this);
				i?.call(this, t), this.requestUpdate(e, a, n);
			},
			configurable: !0,
			enumerable: !0
		};
	}
	static getPropertyOptions(e) {
		return this.elementProperties.get(e) ?? y;
	}
	static _$Ei() {
		if (this.hasOwnProperty(g("elementProperties"))) return;
		let e = m(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(g("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(g("properties"))) {
			let e = this.properties, t = [...f(e), ...p(e)];
			for (let n of t) this.createProperty(n, e[n]);
		}
		let e = this[Symbol.metadata];
		if (e !== null) {
			let t = litPropertyMetadata.get(e);
			if (t !== void 0) for (let [e, n] of t) this.elementProperties.set(e, n);
		}
		this._$Eh = /* @__PURE__ */ new Map();
		for (let [e, t] of this.elementProperties) {
			let n = this._$Eu(e, t);
			n !== void 0 && this._$Eh.set(n, e);
		}
		this.elementStyles = this.finalizeStyles(this.styles);
	}
	static finalizeStyles(e) {
		let t = [];
		if (Array.isArray(e)) {
			let n = new Set(e.flat(1 / 0).reverse());
			for (let e of n) t.unshift(c(e));
		} else e !== void 0 && t.push(c(e));
		return t;
	}
	static _$Eu(e, t) {
		let n = t.attribute;
		return !1 === n ? void 0 : typeof n == "string" ? n : typeof e == "string" ? e.toLowerCase() : void 0;
	}
	constructor() {
		super(), this._$Ep = void 0, this.isUpdatePending = !1, this.hasUpdated = !1, this._$Em = null, this._$Ev();
	}
	_$Ev() {
		this._$ES = new Promise((e) => this.enableUpdating = e), this._$AL = /* @__PURE__ */ new Map(), this._$E_(), this.requestUpdate(), this.constructor.l?.forEach((e) => e(this));
	}
	addController(e) {
		(this._$EO ??= /* @__PURE__ */ new Set()).add(e), this.renderRoot !== void 0 && this.isConnected && e.hostConnected?.();
	}
	removeController(e) {
		this._$EO?.delete(e);
	}
	_$E_() {
		let e = /* @__PURE__ */ new Map(), t = this.constructor.elementProperties;
		for (let n of t.keys()) this.hasOwnProperty(n) && (e.set(n, this[n]), delete this[n]);
		e.size > 0 && (this._$Ep = e);
	}
	createRenderRoot() {
		let e = this.shadowRoot ?? this.attachShadow(this.constructor.shadowRootOptions);
		return s(e, this.constructor.elementStyles), e;
	}
	connectedCallback() {
		this.renderRoot ??= this.createRenderRoot(), this.enableUpdating(!0), this._$EO?.forEach((e) => e.hostConnected?.());
	}
	enableUpdating(e) {}
	disconnectedCallback() {
		this._$EO?.forEach((e) => e.hostDisconnected?.());
	}
	attributeChangedCallback(e, t, n) {
		this._$AK(e, n);
	}
	_$ET(e, t) {
		let n = this.constructor.elementProperties.get(e), r = this.constructor._$Eu(e, n);
		if (r !== void 0 && !0 === n.reflect) {
			let i = (n.converter?.toAttribute === void 0 ? _ : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? _ : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? v)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
			this.C(e, t, n);
		}
		!1 === this.isUpdatePending && (this._$ES = this._$EP());
	}
	C(e, t, { useDefault: n, reflect: r, wrapped: i }, a) {
		n && !(this._$Ej ??= /* @__PURE__ */ new Map()).has(e) && (this._$Ej.set(e, a ?? t ?? this[e]), !0 !== i || a !== void 0) || (this._$AL.has(e) || (this.hasUpdated || n || (t = void 0), this._$AL.set(e, t)), !0 === r && this._$Em !== e && (this._$Eq ??= /* @__PURE__ */ new Set()).add(e));
	}
	async _$EP() {
		this.isUpdatePending = !0;
		try {
			await this._$ES;
		} catch (e) {
			Promise.reject(e);
		}
		let e = this.scheduleUpdate();
		return e != null && await e, !this.isUpdatePending;
	}
	scheduleUpdate() {
		return this.performUpdate();
	}
	performUpdate() {
		if (!this.isUpdatePending) return;
		if (!this.hasUpdated) {
			if (this.renderRoot ??= this.createRenderRoot(), this._$Ep) {
				for (let [e, t] of this._$Ep) this[e] = t;
				this._$Ep = void 0;
			}
			let e = this.constructor.elementProperties;
			if (e.size > 0) for (let [t, n] of e) {
				let { wrapped: e } = n, r = this[t];
				!0 !== e || this._$AL.has(t) || r === void 0 || this.C(t, void 0, n, r);
			}
		}
		let e = !1, t = this._$AL;
		try {
			e = this.shouldUpdate(t), e ? (this.willUpdate(t), this._$EO?.forEach((e) => e.hostUpdate?.()), this.update(t)) : this._$EM();
		} catch (t) {
			throw e = !1, this._$EM(), t;
		}
		e && this._$AE(t);
	}
	willUpdate(e) {}
	_$AE(e) {
		this._$EO?.forEach((e) => e.hostUpdated?.()), this.hasUpdated || (this.hasUpdated = !0, this.firstUpdated(e)), this.updated(e);
	}
	_$EM() {
		this._$AL = /* @__PURE__ */ new Map(), this.isUpdatePending = !1;
	}
	get updateComplete() {
		return this.getUpdateComplete();
	}
	getUpdateComplete() {
		return this._$ES;
	}
	shouldUpdate(e) {
		return !0;
	}
	update(e) {
		this._$Eq &&= this._$Eq.forEach((e) => this._$ET(e, this[e])), this._$EM();
	}
	updated(e) {}
	firstUpdated(e) {}
};
b.elementStyles = [], b.shadowRootOptions = { mode: "open" }, b[g("elementProperties")] = /* @__PURE__ */ new Map(), b[g("finalized")] = /* @__PURE__ */ new Map(), ne?.({ ReactiveElement: b }), (h.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/lit-html/lit-html.js
var x = globalThis, re = (e) => e, S = x.trustedTypes, ie = S ? S.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, ae = "$lit$", C = `lit$${Math.random().toFixed(9).slice(2)}$`, oe = "?" + C, se = `<${oe}>`, w = document, T = () => w.createComment(""), E = (e) => e === null || typeof e != "object" && typeof e != "function", D = Array.isArray, ce = (e) => D(e) || typeof e?.[Symbol.iterator] == "function", O = "[ 	\n\f\r]", k = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, A = /-->/g, j = />/g, M = RegExp(`>|${O}(?:([^\\s"'>=/]+)(${O}*=${O}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), N = /'/g, le = /"/g, ue = /^(?:script|style|textarea|title)$/i, P = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), F = Symbol.for("lit-noChange"), I = Symbol.for("lit-nothing"), de = /* @__PURE__ */ new WeakMap(), L = w.createTreeWalker(w, 129);
function fe(e, t) {
	if (!D(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return ie === void 0 ? t : ie.createHTML(t);
}
var pe = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = k;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === k ? c[1] === "!--" ? o = A : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = M) : (ue.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = M) : o = j : o === M ? c[0] === ">" ? (o = i ?? k, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? M : c[3] === "\"" ? le : N) : o === le || o === N ? o = M : o === A || o === j ? o = k : (o = M, i = void 0);
		let d = o === M && e[t + 1].startsWith("/>") ? " " : "";
		a += o === k ? n + se : l >= 0 ? (r.push(s), n.slice(0, l) + ae + n.slice(l) + C + d) : n + C + (l === -2 ? t : d);
	}
	return [fe(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, R = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = pe(t, n);
		if (this.el = e.createElement(l, r), L.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = L.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(ae)) {
					let t = u[o++], n = i.getAttribute(e).split(C), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? he : r[1] === "?" ? ge : r[1] === "@" ? _e : V
					}), i.removeAttribute(e);
				} else e.startsWith(C) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (ue.test(i.tagName)) {
					let e = i.textContent.split(C), t = e.length - 1;
					if (t > 0) {
						i.textContent = S ? S.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], T()), L.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], T());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === oe) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(C, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += C.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = w.createElement("template");
		return n.innerHTML = e, n;
	}
};
function z(e, t, n = e, r) {
	if (t === F) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = E(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = z(e, i._$AS(e, t.values), i, r)), t;
}
var me = class {
	constructor(e, t) {
		this._$AV = [], this._$AN = void 0, this._$AD = e, this._$AM = t;
	}
	get parentNode() {
		return this._$AM.parentNode;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	u(e) {
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? w).importNode(t, !0);
		L.currentNode = r;
		let i = L.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new B(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new ve(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = L.nextNode(), a++);
		}
		return L.currentNode = w, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, B = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = I, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
	}
	get parentNode() {
		let e = this._$AA.parentNode, t = this._$AM;
		return t !== void 0 && e?.nodeType === 11 && (e = t.parentNode), e;
	}
	get startNode() {
		return this._$AA;
	}
	get endNode() {
		return this._$AB;
	}
	_$AI(e, t = this) {
		e = z(this, e, t), E(e) ? e === I || e == null || e === "" ? (this._$AH !== I && this._$AR(), this._$AH = I) : e !== this._$AH && e !== F && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? ce(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== I && E(this._$AH) ? this._$AA.nextSibling.data = e : this.T(w.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = R.createElement(fe(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new me(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = de.get(e.strings);
		return t === void 0 && de.set(e.strings, t = new R(e)), t;
	}
	k(t) {
		D(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(T()), this.O(T()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = re(e).nextSibling;
			re(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, V = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = I, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = I;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = z(this, e, t, 0), a = !E(e) || e !== this._$AH && e !== F, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = z(this, r[n + o], t, o), s === F && (s = this._$AH[o]), a ||= !E(s) || s !== this._$AH[o], s === I ? e = I : e !== I && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === I ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, he = class extends V {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === I ? void 0 : e;
	}
}, ge = class extends V {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== I);
	}
}, _e = class extends V {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = z(this, e, t, 0) ?? I) === F) return;
		let n = this._$AH, r = e === I && n !== I || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== I && (n === I || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, ve = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		z(this, e);
	}
}, ye = x.litHtmlPolyfillSupport;
ye?.(R, B), (x.litHtmlVersions ??= []).push("3.3.3");
var be = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new B(t.insertBefore(T(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, H = globalThis, U = class extends b {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = be(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return F;
	}
};
U._$litElement$ = !0, U.finalized = !0, H.litElementHydrateSupport?.({ LitElement: U });
var xe = H.litElementPolyfillSupport;
xe?.({ LitElement: U }), (H.litElementVersions ??= []).push("4.2.2");
// src/overlay.ts
var Se = {
	ok: "#4caf50",
	partial: "#ff9800",
	superfluous: "#9e9e9e",
	unsupported: "#f44336"
};
function W(e, t, n = [], r = 0) {
	if (r > 40) return n;
	let i = e instanceof Element && e.shadowRoot ? [e.shadowRoot, ...Array.from(e.children)] : Array.from(e.children ?? []);
	for (let e of i) e instanceof Element && e.localName === t ? n.push(e) : W(e, t, n, r + 1);
	return n;
}
function G(e, t) {
	return W(e, t)[0];
}
function Ce(e) {
	let t = e.getBoundingClientRect();
	if (t.width < 2 || t.height < 2) {
		let n = e.firstElementChild ?? e.shadowRoot?.firstElementChild;
		n && (t = n.getBoundingClientRect());
	}
	if (t.width < 2 || t.height < 2) {
		let n = e.parentElement;
		n && n.childElementCount === 1 && (t = n.getBoundingClientRect());
	}
	return t.width >= 2 && t.height >= 2 ? t : void 0;
}
var we = class {
	constructor(e, t, n, r, i = () => void 0) {
		this.onPick = t, this.onView = n, this.onStatus = r, this.onEdit = i, this.marks = /* @__PURE__ */ new Map(), this.boxes = [], this.scale = 1, this.raf = 0, this.lastView = -1, this.failed = !1, this.onLoad = () => {
			let e = this.frame.contentDocument;
			if (!e) return;
			let t = () => {
				this.raf ||= requestAnimationFrame(() => {
					this.raf = 0, this.draw();
				});
			};
			e.addEventListener("scroll", t, {
				capture: !0,
				passive: !0
			}), this.frame.contentWindow?.addEventListener("resize", t);
		}, this.frame = e;
	}
	start() {
		this.stop(), this.timer = window.setInterval(() => this.scan(), 800), this.frame.addEventListener("load", this.onLoad);
	}
	stop() {
		this.timer && clearInterval(this.timer), this.timer = void 0, this.frame.removeEventListener("load", this.onLoad), this.host && (this.host.innerHTML = "");
	}
	hit(e, t) {
		let n;
		for (let r of this.boxes) {
			let i = Ce(r.el);
			if (!i || e < i.left || e > i.right || t < i.top || t > i.bottom) continue;
			let a = i.width * i.height;
			(!n || a < n.area) && (n = {
				where: r.where,
				area: a
			});
		}
		return n?.where;
	}
	scroll(e, t, n, r) {
		try {
			let i = this.frame.contentDocument, a = this.frame.contentWindow;
			if (!i || !a) return;
			let o = i.elementFromPoint(e, t);
			for (; o?.shadowRoot;) {
				let n = o.shadowRoot.elementFromPoint(e, t);
				if (!n || n === o) break;
				o = n;
			}
			let s = n, c = r;
			for (; o && (s || c);) {
				let e = a.getComputedStyle(o), t = c && o.scrollHeight > o.clientHeight + 1 && /auto|scroll|overlay/.test(e.overflowY), n = s && o.scrollWidth > o.clientWidth + 1 && /auto|scroll|overlay/.test(e.overflowX);
				if (t || n) {
					let e = o.scrollLeft, r = o.scrollTop;
					o.scrollBy(n ? s : 0, t ? c : 0), o.scrollLeft !== e && (s = 0), o.scrollTop !== r && (c = 0);
				}
				o = o.parentElement ?? o.getRootNode().host ?? null;
			}
			(s || c) && a.scrollBy(s, c);
		} catch {}
	}
	setMarks(e) {
		this.marks = e, this.draw();
	}
	scan() {
		try {
			let e = this.frame.contentDocument;
			if (!e?.body) return;
			let t = G(e, "hui-root");
			if (!t) {
				this.boxes = [], this.draw();
				return;
			}
			let n = !!t.lovelace?.editMode;
			n !== this.lastEdit && (this.lastEdit = n, this.onEdit(n));
			let r = typeof t._curView == "number" ? t._curView : 0;
			r !== this.lastView && (this.lastView = r, this.onView(r));
			let i = [], a = `views[${r}]`;
			W(t, "hui-section").forEach((e, t) => {
				let n = Array.isArray(e.path) ? e.path[e.path.length - 1] : typeof e.index == "number" ? e.index : t;
				typeof n == "number" && (G(e, "hui-grid-section")?.cards ?? []).forEach((e, t) => i.push({
					where: `${a}.sections[${n}].cards[${t}]`,
					el: e
				}));
			});
			let o = G(t, "hui-view-header");
			o?.card && i.push({
				where: `${a}.header.card`,
				el: o.card
			}), (o?.badges ?? G(t, "hui-view-badges")?.badges ?? []).forEach((e, t) => i.push({
				where: `${a}.badges[${t}]`,
				el: e
			})), i.length || ((G(t, "hui-masonry-view") ?? G(t, "hui-panel-view"))?.cards ?? []).forEach((e, t) => i.push({
				where: `${a}.cards[${t}]`,
				el: e
			})), this.boxes = i, this.failed && (this.failed = !1, this.onStatus(!0)), this.draw();
		} catch (e) {
			this.failed || (this.failed = !0, this.onStatus(!1, `Befund-Schicht nicht verfügbar (${String(e)}). Das Dashboard bleibt bedienbar.`));
		}
	}
	draw() {
		try {
			let e = this.host;
			if (!e || !this.frame.contentDocument?.body) return;
			let t = this.scale, n = [];
			for (let e of this.boxes) {
				let r = this.marks.get(e.where);
				if (!r) continue;
				let i = Ce(e.el);
				if (!i) continue;
				let a = Se[r.level], o = this.selected === e.where, s = r.level === "ok" ? 1 : 2, c = r.replaced ? "dashed" : "solid", l = r.removed ? "background:repeating-linear-gradient(135deg,rgba(244,67,54,.18) 0 8px,transparent 8px 16px);" : "", u = o ? "box-shadow:0 0 0 3px rgba(3,169,244,.8);" : "";
				if (n.push(`<div style="position:absolute;left:${(i.left - 2) * t}px;top:${(i.top - 2) * t}px;width:${(i.width + 4) * t}px;height:${(i.height + 4) * t}px;border:${s}px ${c} ${a};border-radius:${14 * t}px;box-sizing:border-box;${l}${u}${r.level === "ok" ? "opacity:.45;" : ""}"></div>`), r.level !== "ok" || r.removed || r.replaced) {
					let e = r.replaced ? "→ Kachel" : r.removed ? "entfällt" : String(r.count || "");
					n.push(`<span style="position:absolute;left:${(i.left + 6) * t}px;top:${(i.top + 4) * t}px;border-radius:10px;padding:1px 7px;font:600 11px sans-serif;color:#fff;background:${a};box-shadow:0 1px 3px rgba(0,0,0,.4);">● ${e}</span>`);
				}
			}
			e.innerHTML = n.join("");
		} catch {}
	}
}, K, Te = {
	ok: "geht",
	partial: "teilweise",
	superfluous: "überflüssig",
	unsupported: "geht nicht"
}, Ee = 56, q = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e));
function De(e) {
	return e.toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "display";
}
var Oe = class extends U {
	constructor() {
		super(), this._started = !1, this._pvAgain = !1, this._devices = [], this._dashboards = [], this._deviceId = "", this._viewIdx = 0, this._frameSrc = "", this._busy = !1, this._pvBusy = !1, this._newTitle = "", this._assignPath = "", this._showAll = !1;
	}
	updated() {
		this.hass && !this._started && (this._started = !0, this._init());
	}
	connectedCallback() {
		super.connectedCallback(), this._poll = window.setInterval(() => this._trackView(), 1e3);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._pvTimer && clearTimeout(this._pvTimer), this._poll && clearInterval(this._poll), this._unsub?.(), this._unsub = void 0, this._started = !1;
	}
	async _init() {
		try {
			let [e, t] = await Promise.all([this.hass.callWS({ type: "hapanel/devices" }), this.hass.callWS({ type: "lovelace/dashboards/list" })]);
			this._devices = e, this._dashboards = t.filter((e) => e.mode === "storage");
			let n = "";
			try {
				n = localStorage.getItem("hapanel-editor-device") ?? "";
			} catch {}
			let r = e.find((e) => e.device_id === n) ?? e.find((e) => e.online) ?? e[0];
			r && await this._selectDevice(r.device_id), this._unsub = await this.hass.connection.subscribeEvents((e) => {
				e?.data?.url_path && e.data.url_path === this._dev()?.dashboard && (this._reTimer && clearTimeout(this._reTimer), this._reTimer = window.setTimeout(() => void this._reload(), 500));
			}, "lovelace_updated");
		} catch (e) {
			this._msg = {
				kind: "error",
				text: `Laden fehlgeschlagen: ${q(e)}`
			};
		}
	}
	_dev() {
		return this._devices.find((e) => e.device_id === this._deviceId);
	}
	_hasDash(e) {
		return !!e?.dashboard && this._dashboards.some((t) => t.url_path === e.dashboard);
	}
	async _selectDevice(e) {
		this._deviceId = e;
		try {
			localStorage.setItem("hapanel-editor-device", e);
		} catch {}
		this._cfg = void 0, this._analysis = void 0, this._viewIdx = 0, this._preview = void 0, this._pvErr = void 0;
		let t = this._dev();
		this._newTitle = t ? `Panel ${t.name.split(" · ")[0]}` : "", this._assignPath = "", this._frameSrc = this._hasDash(t) ? `/${t.dashboard}/0` : "", this._hasDash(t) && await this._reload();
	}
	async _reload() {
		let e = this._dev();
		if (e && this._hasDash(e)) try {
			let t;
			try {
				t = await this.hass.callWS({
					type: "lovelace/config",
					url_path: e.dashboard,
					force: !0
				});
			} catch (e) {
				if (e?.code !== "config_not_found") throw e;
				t = { views: [] };
			}
			this._cfg = t, this._analysis = await this.hass.callWS({
				type: "hapanel/analyze",
				config: t,
				url_path: e.dashboard
			}), this._schedulePreview(100);
		} catch (e) {
			this._msg = {
				kind: "error",
				text: `Prüfen fehlgeschlagen: ${q(e)}`
			};
		}
	}
	_trackView() {
		let e = this.renderRoot?.querySelector("iframe"), t = this._cfg?.views ?? [];
		if (!e || !t.length) return;
		let n = "";
		try {
			n = decodeURIComponent(e.contentWindow?.location.pathname.split("/")[2] ?? "");
		} catch {
			return;
		}
		if (!n) return;
		let r = t.findIndex((e) => e.path === n);
		r < 0 && /^\d+$/.test(n) && (r = parseInt(n, 10)), r >= 0 && r < t.length && r !== this._viewIdx && (this._viewIdx = r, this._schedulePreview(300));
	}
	async _create() {
		if (this._dev() && this._newTitle.trim()) {
			this._busy = !0;
			try {
				let e = `panel-${De(this._newTitle)}`, t = 2;
				for (; this._dashboards.some((t) => t.url_path === e);) e = `panel-${De(this._newTitle)}-${t++}`;
				await this.hass.callWS({
					type: "lovelace/dashboards/create",
					url_path: e,
					title: this._newTitle.trim(),
					icon: "mdi:tablet-dashboard",
					mode: "storage",
					show_in_sidebar: !1,
					require_admin: !1
				}), await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: e,
					config: { views: [{
						title: "Start",
						type: "sections",
						sections: [{
							type: "grid",
							cards: []
						}]
					}] }
				}), this._dashboards = [...this._dashboards, {
					url_path: e,
					title: this._newTitle.trim(),
					mode: "storage"
				}], await this._assign(e);
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Anlegen fehlgeschlagen: ${q(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	async _assign(e) {
		let t = this._dev();
		if (t && e) {
			if (!t.online) this._msg = {
				kind: "error",
				text: "Das Display ist nicht verbunden – Zuweisung nicht möglich."
			};
			else try {
				await this.hass.callWS({
					type: "hapanel/device/set_dashboard",
					device_id: t.device_id,
					url_path: e
				}), t.dashboard = e, this._devices = [...this._devices], this._msg = {
					kind: "ok",
					text: `Display zeigt jetzt „${e}“.`
				}, await this._selectDevice(t.device_id);
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Zuweisen fehlgeschlagen: ${q(e)}`
				};
			}
		}
	}
	async _fix(e, t) {
		let n = this._dev();
		if (n && this._cfg && e.target) {
			this._busy = !0;
			try {
				let r = await this.hass.callWS({
					type: "hapanel/apply",
					config: this._cfg,
					targets: t === "remove" ? [e.target] : [],
					replace: t === "replace" && e.replacement ? [{
						path: e.target,
						card: e.replacement
					}] : []
				});
				await this.hass.callWS({
					type: "hapanel/backup/save",
					url_path: n.dashboard,
					config: this._cfg,
					title: this._dashboards.find((e) => e.url_path === n.dashboard)?.title ?? n.dashboard,
					reason: t === "remove" ? "vor Entfernen im Builder" : "vor Ersetzen im Builder"
				}), await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: n.dashboard,
					config: r.config
				}), this._msg = {
					kind: "ok",
					text: t === "remove" ? "Entfernt (Sicherung angelegt)." : "Als Kachel ersetzt (Sicherung angelegt)."
				};
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Beheben fehlgeschlagen: ${q(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	_schedulePreview(e) {
		this._pvTimer && clearTimeout(this._pvTimer), this._pvTimer = window.setTimeout(() => void this._renderPreview(), e);
	}
	async _renderPreview() {
		let e = this._dev();
		if (e && this._cfg) {
			if (this._pvBusy) this._pvAgain = !0;
			else if (!e.online) this._pvErr = "Display nicht verbunden – kein Echtbild.";
			else {
				this._pvBusy = !0, this._pvErr = void 0;
				try {
					let t = await this.hass.callWS({
						type: "hapanel/preview",
						device_id: e.device_id,
						config: this._cfg,
						view: this._viewIdx,
						scale: .5,
						quality: 80,
						full: !0
					});
					this._preview = {
						url: `data:image/jpeg;base64,${t.image}`,
						w: t.width,
						h: t.height,
						at: Date.now()
					};
				} catch (e) {
					this._pvErr = q(e);
				} finally {
					this._pvBusy = !1, this._pvAgain && (this._pvAgain = !1, this._schedulePreview(200));
				}
			}
		}
	}
	_entries() {
		let e = [], t = (n) => {
			let r = n.findings.filter((e) => e.level !== "ok");
			r.length && e.push({
				node: n,
				findings: r
			}), n.children.forEach(t);
		};
		return this._analysis && t(this._analysis.tree), this._showAll ? e : e.filter((e) => e.node.path[0] !== "views" || e.node.path[1] === this._viewIdx);
	}
	_renderList() {
		if (!this._analysis) return P`<div class="hint">Prüft …</div>`;
		let e = this._entries();
		return P`<div class="list-head">
        <b>Prüfliste</b>
        <label><input type="checkbox" .checked=${this._showAll} @change=${(e) => this._showAll = e.target.checked} /> alle Ansichten</label>
      </div>
      <div class="hint">Gegen HA Panel ${this._analysis.app_version}. Aktualisiert sich nach jedem Speichern in HA.</div>
      ${e.length ? e.map((e) => P`<div class="entry">
              <div class="entry-head"><span class="dot ${e.node.level}"></span><b>${e.node.label}</b><span class="lvl">${Te[e.node.level]}</span></div>
              ${e.findings.map((e) => P`<div class="finding">
                  <span class="dot ${e.level}"></span>
                  <span class="txt">${e.message}</span>
                  ${e.target && e.replacement ? P`<button class="small primary" ?disabled=${this._busy} @click=${() => this._fix(e, "replace")}>Als Kachel</button>` : I}
                  ${e.target && e.level !== "partial" ? P`<button class="small" ?disabled=${this._busy} @click=${() => this._fix(e, "remove")}>Entfernen</button>` : I}
                </div>`)}
            </div>`) : P`<div class="msg ok">Keine Einschränkungen${this._showAll ? "" : " in dieser Ansicht"}.</div>`}`;
	}
	_renderSetup(e) {
		return P`<section class="box setup">
      <h3>Dashboard für ${e.name}</h3>
      <p>
        ${e.dashboard ? P`Das Display ist auf „${e.dashboard}“ eingestellt, das es in HA nicht als Dashboard gibt.` : P`Das Display hat noch kein Dashboard.`}
      </p>
      <div class="row">
        <input .value=${this._newTitle} placeholder="Titel" @input=${(e) => this._newTitle = e.target.value} />
        <button class="primary" ?disabled=${this._busy || !this._newTitle.trim()} @click=${() => this._create()}>Neu anlegen und zuweisen</button>
      </div>
      <div class="row">
        <select @change=${(e) => this._assignPath = e.target.value}>
          <option value="">– vorhandenes Dashboard –</option>
          ${this._dashboards.map((e) => P`<option value=${e.url_path}>${e.title} (${e.url_path})</option>`)}
        </select>
        <button ?disabled=${this._busy || !this._assignPath} @click=${() => this._assign(this._assignPath)}>Zuweisen</button>
      </div>
    </section>`;
	}
	_frameSize(e) {
		let t = e.density || 1.5;
		return {
			w: Math.round(e.width / t),
			h: Math.min(Math.round(e.height / t) + Ee, Math.round(window.innerHeight * .85))
		};
	}
	render() {
		let e = this._dev(), t = e ? this._dashboards.find((t) => t.url_path === e.dashboard) : void 0;
		return P`
      <div class="bar">
        <select @change=${(e) => void this._selectDevice(e.target.value)}>
          ${this._devices.map((e) => P`<option value=${e.device_id} ?selected=${e.device_id === this._deviceId}>${e.online ? "●" : "○"} ${e.name}</option>`)}
        </select>
        ${t ? P`<span class="dash">Dashboard: <b>${t.title}</b> (${t.url_path})</span>
              <select
                title="Anderes Dashboard zuweisen"
                @change=${(t) => {
			let n = t.target, r = n.value;
			n.value = "", r === "__new" ? (e.dashboard = "", this._devices = [...this._devices], this._frameSrc = "", this._cfg = void 0) : r && confirm(`Dem Display „${r}“ zuweisen?`) && this._assign(r);
		}}
              >
                <option value="">Zuweisung ändern …</option>
                <option value="__new">Neues Dashboard anlegen …</option>
                ${this._dashboards.filter((e) => e.url_path !== t.url_path).map((e) => P`<option value=${e.url_path}>${e.title}</option>`)}
              </select>` : I}
      </div>
      ${this._msg ? P`<div class="msg ${this._msg.kind}" @click=${() => this._msg = void 0}>${this._msg.text}</div>` : I}
      ${e ? this._hasDash(e) ? (() => {
			let t = this._frameSize(e);
			return P`<div class="main ${this.narrow ? "narrow" : ""}">
                <div class="frame-col">
                  <div class="hint">HA-Editor in Displaybreite (${t.w} px). Bearbeiten über ⋮ → „Dashboard bearbeiten“.</div>
                  <iframe src=${this._frameSrc} style="width:${t.w}px;height:${t.h}px" title="HA-Dashboard"></iframe>
                </div>
                <section class="box side">
                  ${this._renderList()}
                  <div class="pv-head">
                    <b>Echtbild</b>
                    <button class="small" ?disabled=${this._pvBusy} @click=${() => this._schedulePreview(0)}>${this._pvBusy ? "rendert …" : "Neu"}</button>
                  </div>
                  ${this._pvErr ? P`<div class="msg error">${this._pvErr}</div>` : I}
                  ${this._preview ? P`<img class="${this._pvBusy ? "busy" : ""}" src=${this._preview.url} style="aspect-ratio:${this._preview.w}/${this._preview.h}" alt="Echtbild" />` : I}
                </section>
              </div>`;
		})() : this._renderSetup(e) : P`<div class="hint">Noch kein Display angemeldet. Die App meldet sich beim Start bei HA an.</div>`}
    `;
	}
};
K = Oe, K.properties = {
	hass: { attribute: !1 },
	narrow: { type: Boolean },
	_devices: { state: !0 },
	_dashboards: { state: !0 },
	_deviceId: { state: !0 },
	_cfg: { state: !0 },
	_analysis: { state: !0 },
	_viewIdx: { state: !0 },
	_frameSrc: { state: !0 },
	_busy: { state: !0 },
	_msg: { state: !0 },
	_preview: { state: !0 },
	_pvBusy: { state: !0 },
	_pvErr: { state: !0 },
	_newTitle: { state: !0 },
	_assignPath: { state: !0 },
	_showAll: { state: !0 }
}, K.styles = o`
    :host { display: block; }
    .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
    .dash { opacity: 0.85; }
    .main { display: flex; gap: 16px; align-items: flex-start; }
    .main.narrow { flex-direction: column; }
    .frame-col { flex: none; }
    iframe { display: block; border: 1px solid var(--divider-color, #444); border-radius: 12px; background: var(--primary-background-color, #111); }
    .side { flex: 1; min-width: 280px; max-width: 520px; position: sticky; top: 8px; max-height: calc(100vh - 120px); overflow: auto; }
    .box { background: var(--card-background-color, #1c1c1c); border-radius: 12px; padding: 12px; border: 1px solid var(--divider-color, #333); }
    .setup { max-width: 640px; }
    .list-head, .pv-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .pv-head { margin-top: 16px; }
    .side img { display: block; width: 100%; height: auto; border-radius: 10px; margin-top: 8px; }
    .side img.busy { opacity: 0.6; }
    .entry { border-top: 1px solid var(--divider-color, #333); padding: 8px 0; }
    .entry-head { display: flex; align-items: center; gap: 6px; font-size: 13px; }
    .entry-head b { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .lvl { opacity: 0.7; font-size: 12px; }
    .finding { display: flex; align-items: baseline; gap: 6px; font-size: 12px; margin: 4px 0 0 4px; }
    .finding .txt { flex: 1; }
    .dot { width: 9px; height: 9px; border-radius: 50%; flex: none; display: inline-block; }
    .dot.ok { background: var(--success-color, #4caf50); }
    .dot.partial { background: var(--warning-color, #ff9800); }
    .dot.superfluous { background: var(--disabled-color, #9e9e9e); }
    .dot.unsupported { background: var(--error-color, #f44336); }
    h3 { margin: 0 0 8px; font-size: 16px; }
    .hint { opacity: 0.7; font-size: 12px; padding: 4px 0; }
    .msg { padding: 8px 10px; border-radius: 8px; margin: 6px 0; cursor: pointer; font-size: 13px; }
    .msg.error { background: rgba(244, 67, 54, 0.18); }
    .msg.ok { background: rgba(76, 175, 80, 0.18); }
    .msg.info { background: rgba(3, 169, 244, 0.15); }
    .row { display: flex; gap: 8px; margin: 8px 0; flex-wrap: wrap; }
    button, select, input {
      font: inherit; font-size: 13px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 8px; padding: 6px 10px;
    }
    button { cursor: pointer; }
    button:disabled { opacity: 0.45; cursor: default; }
    button.primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button.small { padding: 3px 8px; font-size: 12px; }
  `, customElements.get("hapanel-editor") || customElements.define("hapanel-editor", Oe);
// src/hapanel-builder.ts
var J, Y = 56, X = {
	ok: "geht",
	superfluous: "überflüssig",
	partial: "teilweise",
	unsupported: "geht nicht"
}, Z = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e));
function Q(e, t, n) {
	if (Array.isArray(e)) return e.map((e) => Q(e, t, n));
	if (e && typeof e == "object") {
		let r = {};
		for (let [i, a] of Object.entries(e)) r[i] = i === "navigation_path" && typeof a == "string" && (a === `/${t}` || a.startsWith(`/${t}/`)) ? `/${n}` + a.slice(t.length + 1) : Q(a, t, n);
		return r;
	}
	return e;
}
var ke = (e) => e?.type === "custom:bubble-card" && e?.card_type === "pop-up";
function Ae(e) {
	let t = e?.type, n = e?.grid_options ?? {}, r = t === "tile" ? 6 : t === "button" || t === "shortcut" ? 3 : 12, i = typeof n.columns == "number" ? n.columns : n.columns === "full" ? 12 : r, a = e?.features?.length ?? 0, o = +(t === "tile" && (a === 0 || e?.features_position === "inline")), s = typeof n.rows == "number" ? n.rows : n.rows === "auto" ? 0 : o;
	return {
		cols: Math.min(12, Math.max(1, i)),
		rows: Math.max(0, s)
	};
}
var $ = class extends U {
	constructor() {
		super(), this._config = null, this._loaded = !1, this._nodes = /* @__PURE__ */ new Map(), this._overlayFor = "", this._frameUrl = "", this._dashboards = [], this._selected = "", this._snapshot = "", this._choice = {}, this._busy = !1, this._backups = [], this._newTitle = "", this._newPath = "", this._devices = [], this._device = "", this._viewIdx = 0, this._previewBusy = !1, this._previewStale = !1, this._mode = "ha", this._tab = "build", this._interactive = !1, this._haEdit = !1, this._gallery = [], this._galleryBusy = !1;
	}
	updated(e) {
		if (this.hass && !this._loaded && (this._loaded = !0, this._loadDashboards(), this._loadDevices(), this.hass.connection.subscribeEvents((e) => {
			e?.data?.url_path === this._selected && this._analysis && (this._reTimer && clearTimeout(this._reTimer), this._reTimer = window.setTimeout(() => void this._analyze(!0), 600));
		}, "lovelace_updated").then((e) => this._unsubUpdated = e).catch(() => void 0)), this._syncOverlay(), this._overlayHost(), e.has("_hover")) {
			let e = this.renderRoot.querySelector(".hover-tip");
			e && this._placeTip(e);
		}
		(e.has("_analysis") || e.has("_choice") || e.has("_sel")) && this._pushMarks();
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._pvTimer && clearTimeout(this._pvTimer), this._overlay?.stop(), this._overlay = void 0, this._overlayFor = "", this._unsubUpdated?.(), this._unsubUpdated = void 0, this._loaded = !1;
	}
	_syncOverlay() {
		let e = this.renderRoot.querySelector("iframe.ha");
		!e || this._mode !== "ha" ? this._overlay && !e && (this._overlay.stop(), this._overlay = void 0, this._overlayFor = "") : this._overlay && this._overlayFor === this._selected || (this._overlay?.stop(), this._overlay = new we(e, (e) => {
			this._sel = e;
		}, (e) => {
			e !== this._viewIdx && (this._viewIdx = e, this._sel = void 0, this._gallery = [], this._schedulePreview(0));
		}, (e, t) => this._layerMsg = e ? void 0 : t, (e) => this._haEdit = e), this._overlayFor = this._selected, this._overlay.start(), this._overlayHost(), this._pushMarks());
	}
	_pushMarks() {
		if (!this._overlay) return;
		let e = /* @__PURE__ */ new Map();
		for (let [t, n] of this._nodes) {
			if (n.kind !== "card" && n.kind !== "badge") continue;
			let r = 0, i = (e) => {
				r += e.findings.filter((e) => e.level !== "ok").length, e.children.forEach(i);
			};
			i(n), e.set(t, {
				level: n.level,
				removed: this._removed(n),
				replaced: n.findings.some((e) => e.replacement && e.where === n.where && this._choice[e.where]),
				count: r,
				label: n.label
			});
		}
		this._overlay.selected = this._sel, this._overlay.setMarks(e);
	}
	_frameSize() {
		let e = this._dev(), t = e && e.density ? e.density : 1.5, n = e ? Math.round(e.width / t) : 480, r = (e ? Math.round(e.height / t) : 960) + Y, i = Math.min(1, window.innerHeight * .8 / r);
		return {
			w: n,
			h: r,
			s: Math.round(i * 1e3) / 1e3
		};
	}
	_framePoint(e, t) {
		let n = e.currentTarget.parentElement.getBoundingClientRect();
		return {
			x: (e.clientX - n.left) / t,
			y: (e.clientY - n.top) / t
		};
	}
	_shieldDown(e) {
		e.currentTarget.setPointerCapture(e.pointerId), this._drag = {
			x: e.clientX,
			y: e.clientY,
			moved: !1
		};
	}
	_overlayHost() {
		let e = this._overlay;
		if (!e) return;
		let t = this.renderRoot.querySelector(".marks"), n = this._frameSize().s;
		t && (e.host !== t || e.scale !== n) && (e.host = t, e.scale = n, e.draw());
	}
	_setHover(e) {
		if (!e) {
			this._hover &&= void 0;
			return;
		}
		if (this._hover?.where !== e.where) {
			this._hover = e;
			return;
		}
		this._hover.x = e.x, this._hover.y = e.y;
		let t = this.renderRoot.querySelector(".hover-tip");
		t && this._placeTip(t);
	}
	_placeTip(e) {
		let t = this._hover;
		if (!t) return;
		let n = e.offsetWidth || 300, r = t.x + 16 + n > window.innerWidth ? t.x - 16 - n : t.x + 16;
		e.style.left = `${Math.max(4, r)}px`, e.style.top = `${Math.min(t.y + 16, window.innerHeight - (e.offsetHeight || 80) - 4)}px`;
	}
	_renderHover() {
		let e = this._hover, t = e ? this._nodes.get(e.where) : void 0;
		if (!e || !t) return I;
		let n = t.findings.filter((e) => e.level !== "ok"), r = [], i = (e) => {
			e.children.forEach((e) => {
				r.push(...e.findings.filter((e) => e.level !== "ok")), i(e);
			});
		};
		i(t);
		let a = [...n, ...r], o = t.findings.some((e) => e.replacement && e.where === t.where && this._choice[e.where]), s = this._removed(t);
		return P`<div class="hover-tip">
      <div class="tip-head"><span class="tag ${t.level}">${X[t.level]}</span> <b>${t.label}</b></div>
      ${o ? P`<div class="tip-note">wird auf dem Display als Kachel dargestellt</div>` : I}
      ${s ? P`<div class="tip-note">wird entfernt</div>` : I}
      ${a.length ? P`<ul>
            ${a.slice(0, 8).map((e) => P`<li><span class="dot ${e.level}"></span>${e.message}</li>`)}
            ${a.length > 8 ? P`<li>… ${a.length - 8} weitere – antippen für Details</li>` : I}
          </ul>` : P`<div class="tip-note">Keine Einschränkungen.</div>`}
    </div>`;
	}
	_shieldMove(e, t) {
		let n = this._drag;
		if (!n) {
			let n = this._framePoint(e, t), r = this._overlay?.hit(n.x, n.y);
			this._setHover(r ? {
				where: r,
				x: e.clientX,
				y: e.clientY
			} : void 0);
			return;
		}
		let r = n.x - e.clientX, i = n.y - e.clientY;
		if (!n.moved && Math.hypot(r, i) < 6) return;
		n.moved = !0, this._setHover(void 0), n.x = e.clientX, n.y = e.clientY;
		let a = this._framePoint(e, t);
		this._overlay?.scroll(a.x, a.y, r / t, i / t);
	}
	_shieldUp(e, t) {
		let n = this._drag;
		if (this._drag = void 0, !n || n.moved) return;
		let r = this._framePoint(e, t), i = this._overlay?.hit(r.x, r.y);
		i && (this._sel = i);
	}
	_shieldWheel(e, t) {
		e.preventDefault();
		let n = this._framePoint(e, t);
		this._overlay?.scroll(n.x, n.y, e.deltaX, e.deltaY);
	}
	_frameSrc() {
		let e = this._get(["views", this._viewIdx]) ?? {};
		return `/${this._selected}/${e.path ?? this._viewIdx}`;
	}
	async _loadDashboards() {
		try {
			let e = await this.hass.callWS({ type: "lovelace/dashboards/list" });
			this._dashboards = e.filter((e) => e.mode === "storage").sort((e, t) => e.title.localeCompare(t.title));
			let t = this._remember();
			t && this._dashboards.some((e) => e.url_path === t) && (this._selected = t);
		} catch (e) {
			this._message = {
				kind: "error",
				text: `Dashboards konnten nicht geladen werden: ${Z(e)}`
			};
		}
	}
	_remember(e) {
		try {
			return e !== void 0 && localStorage.setItem("hapanel-builder.dashboard", e), localStorage.getItem("hapanel-builder.dashboard");
		} catch {
			return null;
		}
	}
	async _fetchConfig() {
		return this.hass.callWS({
			type: "lovelace/config",
			url_path: this._selected,
			force: !0
		});
	}
	async _analyze(e = !1) {
		if (!this._selected) return;
		let t = e ? this._choice : void 0;
		this._busy = !0, this._message = void 0;
		try {
			this._remember(this._selected), this._config = await this._fetchConfig(), this._snapshot = JSON.stringify(this._config), this._analysis = await this.hass.callWS({
				type: "hapanel/analyze",
				url_path: this._selected,
				config: this._config
			});
			let n = {};
			this._walkFindings(this._analysis.tree, (e) => {
				e.target && (n[e.where] = t && e.where in t ? t[e.where] : e.default);
			}), this._choice = n, this._nodes = /* @__PURE__ */ new Map(), this._index(this._analysis.tree);
			let r = this._views().length;
			this._viewIdx >= r && (this._viewIdx = 0), (!e || this._sel && !this._nodes.has(this._sel)) && (this._sel = void 0), e || (this._frameUrl = this._frameSrc(), this._gallery = []), await this._loadBackups(), await this._loadDevices(), this._schedulePreview(0);
		} catch (e) {
			this._analysis = void 0, this._message = {
				kind: "error",
				text: `Prüfung fehlgeschlagen: ${Z(e)}`
			};
		} finally {
			this._busy = !1;
		}
	}
	async _loadBackups() {
		try {
			this._backups = await this.hass.callWS({
				type: "hapanel/backup/list",
				url_path: this._selected
			});
		} catch {
			this._backups = [];
		}
	}
	_walkFindings(e, t) {
		e.findings.forEach(t), e.children.forEach((e) => this._walkFindings(e, t));
	}
	_targets() {
		let e = [];
		return this._analysis && this._walkFindings(this._analysis.tree, (t) => {
			t.target && !t.replacement && this._choice[t.where] && e.push(t.target);
		}), e;
	}
	_replacements() {
		let e = [];
		return this._analysis && this._walkFindings(this._analysis.tree, (t) => {
			t.target && t.replacement && this._choice[t.where] && e.push({
				path: t.target,
				card: t.replacement
			});
		}), e;
	}
	_changeCount() {
		return this._targets().length + this._replacements().length;
	}
	async _cleaned() {
		return (await this.hass.callWS({
			type: "hapanel/apply",
			config: this._config,
			targets: this._targets(),
			replace: this._replacements()
		})).config;
	}
	async _applyInPlace() {
		let e = this._changeCount();
		if (!e) return;
		let t = this._dashboards.find((e) => e.url_path === this._selected)?.title ?? this._selected;
		if (confirm(`${e} Änderung(en) in „${t}“ speichern?\nVorher wird eine Sicherung angelegt.`)) {
			this._busy = !0;
			try {
				let n = await this._fetchConfig();
				if (JSON.stringify(n) !== this._snapshot) {
					this._message = {
						kind: "error",
						text: "Das Dashboard wurde seit der Prüfung geändert. Bitte neu prüfen."
					};
					return;
				}
				await this.hass.callWS({
					type: "hapanel/backup/save",
					url_path: this._selected,
					title: t,
					reason: "Vor Bereinigung",
					config: n
				});
				let r = await this._cleaned();
				await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: this._selected,
					config: r
				}), await this._analyze(), this._message = {
					kind: "ok",
					text: `${e} Änderung(en) gespeichert. Sicherung angelegt.`
				};
			} catch (e) {
				this._message = {
					kind: "error",
					text: `Speichern fehlgeschlagen: ${Z(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	async _saveAsNew() {
		let e = this._newPath.trim(), t = this._newTitle.trim() || e;
		if (!/^[a-z0-9_]+-[a-z0-9_-]+$/.test(e)) this._message = {
			kind: "error",
			text: "URL-Pfad: nur Kleinbuchstaben, Ziffern, _ und -, mit mindestens einem Bindestrich."
		};
		else if (this._dashboards.some((t) => t.url_path === e)) this._message = {
			kind: "error",
			text: `Dashboard „${e}“ existiert bereits.`
		};
		else {
			this._busy = !0;
			try {
				let n = Q(await this._cleaned(), this._selected, e);
				await this.hass.callWS({
					type: "lovelace/dashboards/create",
					url_path: e,
					title: t,
					icon: "mdi:tablet-dashboard",
					show_in_sidebar: !1,
					require_admin: !1,
					mode: "storage"
				}), await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: e,
					config: n
				}), await this._loadDashboards(), this._message = {
					kind: "ok",
					text: `Dashboard „${t}“ (${e}) angelegt.`
				}, this._newPath = "", this._newTitle = "";
			} catch (e) {
				this._message = {
					kind: "error",
					text: `Anlegen fehlgeschlagen: ${Z(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	async _restore(e) {
		if (confirm(`Sicherung vom ${this._date(e.created)} wiederherstellen?\nDer aktuelle Stand wird vorher ebenfalls gesichert.`)) {
			this._busy = !0;
			try {
				let t = await this._fetchConfig(), { config: n } = await this.hass.callWS({
					type: "hapanel/backup/get",
					backup_id: e.id
				});
				await this.hass.callWS({
					type: "hapanel/backup/save",
					url_path: this._selected,
					title: e.title,
					reason: "Vor Wiederherstellung",
					config: t
				}), await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: this._selected,
					config: n
				}), await this._analyze(), this._message = {
					kind: "ok",
					text: "Sicherung wiederhergestellt."
				};
			} catch (e) {
				this._message = {
					kind: "error",
					text: `Wiederherstellen fehlgeschlagen: ${Z(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	_index(e) {
		this._nodes.set(e.where, e), e.children.forEach((e) => this._index(e));
	}
	_get(e) {
		let t = this._config;
		for (let n of e) {
			if (t == null) return;
			t = t[n];
		}
		return t;
	}
	_views() {
		return this._analysis?.tree.children.filter((e) => e.kind === "view") ?? [];
	}
	_removed(e) {
		return e.findings.some((t) => t.target && !t.replacement && t.where === e.where && this._choice[t.where]);
	}
	_setChoice(e, t) {
		this._choice = {
			...this._choice,
			[e]: t
		}, this._schedulePreview(1500);
	}
	_setAll(e, t) {
		if (!this._analysis) return;
		let n = { ...this._choice };
		this._walkFindings(this._analysis.tree, (r) => {
			r.target && (e === "all" || r.level === e) && (n[r.where] = t);
		}), this._choice = n, this._schedulePreview(1500);
	}
	async _loadDevices() {
		try {
			this._devices = await this.hass.callWS({ type: "hapanel/devices" });
		} catch {
			this._devices = [];
			return;
		}
		if (this._devices.some((e) => e.device_id === this._device)) return;
		let e = null;
		try {
			e = localStorage.getItem("hapanel-builder.device");
		} catch {}
		let t = this._devices.find((t) => t.device_id === e) ?? this._devices.find((e) => e.online && e.dashboard === this._selected) ?? this._devices.find((e) => e.online) ?? this._devices[0];
		this._device = t?.device_id ?? "";
	}
	_dev() {
		return this._devices.find((e) => e.device_id === this._device);
	}
	_schedulePreview(e) {
		this._pvTimer && clearTimeout(this._pvTimer), this._analysis && this._device && (this._previewStale = !0, this._pvTimer = window.setTimeout(() => void this._loadPreview(), e));
	}
	async _loadPreview() {
		if (!this._analysis || !this._device) return;
		if (this._previewBusy) {
			this._schedulePreview(800);
			return;
		}
		this._previewBusy = !0, this._previewError = void 0;
		let e = this._viewIdx;
		try {
			if (await this._loadDevices(), !this._dev()?.online) throw Error("Das Display ist gerade nicht mit HA verbunden.");
			let t = await this._cleaned(), n = await this.hass.callWS({
				type: "hapanel/preview",
				device_id: this._device,
				config: t,
				view: e,
				scale: .5,
				quality: 80,
				full: !0
			});
			this._preview = {
				url: `data:image/jpeg;base64,${n.image}`,
				width: n.width,
				height: n.height,
				ms: n.duration_ms ?? 0,
				at: Date.now(),
				view: e
			}, this._previewStale = e !== this._viewIdx;
		} catch (e) {
			this._previewError = Z(e);
		} finally {
			this._previewBusy = !1;
		}
	}
	async _loadGallery(e) {
		if (this._analysis && this._device && !this._galleryBusy) {
			this._galleryBusy = !0, this._gallery = [], this._previewError = void 0;
			try {
				let t = await this._cleaned(), n = [], r = this._views().filter((t) => e || t.path[1] === this._viewIdx);
				for (let t of r) {
					let r = t.path[1], i = this._get(t.path) ?? {}, a = i.title ?? i.path ?? `Ansicht ${r + 1}`;
					e && n.push({
						label: a,
						view: r
					});
					for (let e of this._popups(t)) {
						let t = this._get(e.path);
						t?.hash && n.push({
							label: `${a} · Pop-up ${t.hash}`,
							view: r,
							popup: String(t.hash)
						});
					}
				}
				n.length || (this._previewError = "Diese Ansicht hat keine Pop-ups.");
				for (let e of n) try {
					let n = await this.hass.callWS({
						type: "hapanel/preview",
						device_id: this._device,
						config: t,
						view: e.view,
						scale: .5,
						quality: 80,
						full: !0,
						popup: e.popup ?? ""
					});
					this._gallery = [...this._gallery, {
						label: e.label,
						url: `data:image/jpeg;base64,${n.image}`,
						width: n.width,
						height: n.height
					}];
				} catch (t) {
					this._gallery = [...this._gallery, {
						label: `${e.label} – ${Z(t)}`,
						url: "",
						width: 1,
						height: 1
					}];
				}
			} catch (e) {
				this._previewError = Z(e);
			} finally {
				this._galleryBusy = !1;
			}
		}
	}
	_date(e) {
		try {
			return new Date(e).toLocaleString("de-DE", {
				dateStyle: "short",
				timeStyle: "short"
			});
		} catch {
			return e;
		}
	}
	_toggleMenu() {
		this.dispatchEvent(new Event("hass-toggle-menu", {
			bubbles: !0,
			composed: !0
		}));
	}
	_finding(e, t) {
		return P`<li class="finding">
      <label>${e.target ? P`<input
          type="checkbox"
          .checked=${!!this._choice[e.where]}
          @change=${(t) => this._setChoice(e.where, t.target.checked)}
          title=${e.replacement ? "Beim Anwenden als Kachel darstellen" : "Beim Anwenden entfernen"}
        />` : P`<span class="nobox"></span>`}<span class="dot ${e.level}"></span
        ><span>${t ? P`<b>${t}:</b> ` : I}${e.message}</span></label
      >
    </li>`;
	}
	_findingsDeep(e, t = !0) {
		return [...e.findings.map((n) => this._finding(n, t ? void 0 : e.label)), ...e.children.flatMap((e) => this._findingsDeep(e, !1))];
	}
	_select(e, t) {
		t?.stopPropagation(), this._sel = this._sel === e.where ? void 0 : e.where;
	}
	_cls(e) {
		return [
			"lvl-" + e.level,
			this._removed(e) ? "removed" : "",
			this._sel === e.where ? "selected" : ""
		].join(" ");
	}
	_cardBox(e, t = !1) {
		let n = this._get(e.path);
		if (ke(n)) return I;
		let { cols: r, rows: i } = Ae(n), a = t ? "" : `grid-column: span ${r};${i ? `grid-row: span ${i};` : ""}`, o = Array.isArray(n?.visibility) && n.visibility.length > 0, s = e.children.filter((e) => e.kind === "card"), c = n?.type, l = s.length === 0 ? I : c === "horizontal-stack" ? P`<div class="stack h">${s.map((e) => this._cardBox(e, !0))}</div>` : c === "grid" ? P`<div class="stack g" style="grid-template-columns:repeat(${n?.columns ?? 3},1fr)">
                ${s.map((e) => this._cardBox(e, !0))}
              </div>` : P`<div class="stack v">${s.map((e) => this._cardBox(e, !0))}</div>`, u = e.findings.filter((e) => e.level !== "ok").length;
		return P`<div class="card ${this._cls(e)}" style=${a} @click=${(t) => this._select(e, t)}>
      <div class="ctitle">
        <span class="dot ${e.level}"></span>
        <span class="clabel">${e.label}</span>
        ${o ? P`<span class="badge" title="Sichtbarkeitsbedingung">bedingt</span>` : I}
        ${u ? P`<span class="badge">${u}</span>` : I}
      </div>
      ${l}
    </div>`;
	}
	_popups(e, t = []) {
		for (let n of e.children) n.kind === "card" && ke(this._get(n.path)) ? t.push(n) : this._popups(n, t);
		return t;
	}
	_renderView(e) {
		let t = this._get(e.path) ?? {}, n = e.children.find((e) => e.kind === "header"), r = e.children.find((e) => e.kind === "badges"), i = e.children.find((e) => e.kind === "footer"), a = e.children.filter((e) => e.kind === "section"), o = t?.header?.badges_position === "top", s = this._dev(), c = s ? Math.round(s.width / (s.density || 1)) : 480, l = c <= 600 ? 8 : 32, u = (t.sections ?? []).map((e) => Math.max(1, e?.column_span ?? 1)).reduce((e, t) => e + t, 0), d = Math.min(Math.max(1, Math.floor((c + l) / (320 + l))), Math.max(1, t.max_columns ?? 4)), f = u > 0 ? Math.min(d, u) : 1, p = r ? P`<div class="badges">
          ${r.children.map((e) => P`<span class="pill ${this._cls(e)}" @click=${(t) => this._select(e, t)}
              ><span class="dot ${e.level}"></span>${e.label.replace(/^Badge /, "")}</span
            >`)}
        </div>` : I, m = n?.children.find((e) => e.kind === "card"), h = this._popups(e);
		return P`
      <div class="viewhint">
        Raster für ${s ? s.name : "480 dp Breite"} · ${c} dp · ${f} Spalte${f > 1 ? "n" : ""}
      </div>
      ${o ? p : I}
      ${m ? P`<div class="headercard">${this._cardBox(m, !0)}</div>` : I}
      ${o ? I : p}
      <div class="sections" style="grid-template-columns:repeat(${f},minmax(0,1fr))">
        ${a.map((e) => {
			let t = this._get(e.path) ?? {}, n = Math.min(f, Math.max(1, t.column_span ?? 1)), r = e.findings.filter((e) => e.level !== "ok").length;
			return P`<div class="section ${this._sel === e.where ? "selected" : ""}" style="grid-column: span ${n}">
            ${r || (t.visibility?.length ?? 0) ? P`<div class="shead" @click=${(t) => this._select(e, t)}>
                  <span class="dot ${e.findings.length ? e.level : "ok"}"></span>${e.label}
                  ${t.visibility?.length ? P`<span class="badge">bedingt</span>` : I}
                </div>` : I}
            <div class="grid">${e.children.map((e) => this._cardBox(e))}</div>
          </div>`;
		})}
      </div>
      ${i ? P`<div class="footer">
            <div class="flabel">Fußzeile</div>
            ${i.children.filter((e) => e.kind === "card").map((e) => this._cardBox(e, !0))}
          </div>` : I}
      ${h.length ? P`<div class="popups">
            <div class="flabel">Pop-ups (erscheinen auf Tipp)</div>
            ${h.map((e) => P`<div class="section popup ${this._cls(e)}">
                <div class="shead" @click=${(t) => this._select(e, t)}>
                  <span class="dot ${e.level}"></span>${e.label}
                </div>
                <div class="grid">${e.children.map((e) => this._cardBox(e))}</div>
              </div>`)}
          </div>` : I}
    `;
	}
	_renderGeneral(e) {
		let t = [
			...this._analysis.tree.findings.map((e) => this._finding(e, "Dashboard")),
			...e.findings.map((e) => this._finding(e, "Ansicht")),
			...e.children.filter((e) => e.kind === "header" || e.kind === "footer" || e.kind === "badges").flatMap((e) => e.findings.map((t) => this._finding(t, e.label)))
		];
		return t.length ? P`<div class="general"><div class="flabel">Dashboard und Ansicht</div><ul>${t}</ul></div>` : I;
	}
	_renderDetail() {
		let e = this._sel ? this._nodes.get(this._sel) : void 0;
		if (!e) return P`<p class="hint">Karte, Badge oder Abschnitt antippen, um Details zu sehen.</p>`;
		let t = this._findingsDeep(e);
		return P`<div class="detail">
      <div class="dhead">
        <span class="tag ${e.level}">${X[e.level]}</span>
        <b>${e.label}</b>
        <code>${e.where}</code>
        <button class="icon small" @click=${() => this._sel = void 0} title="Schließen">✕</button>
      </div>
      ${t.length ? P`<ul>${t}</ul>` : P`<p class="hint">Keine Hinweise – wird so dargestellt.</p>`}
    </div>`;
	}
	_renderPreview() {
		let e = this._dev(), t = this._preview, n = t ? Math.round((Date.now() - t.at) / 1e3) : 0;
		return P`<section class="card-box preview">
      <h2>Echtbild</h2>
      <div class="row">
        <select
          .value=${this._device}
          @change=${(e) => {
			this._device = e.target.value;
			try {
				localStorage.setItem("hapanel-builder.device", this._device);
			} catch {}
			this._preview = void 0, this._schedulePreview(0);
		}}
        >
          ${this._devices.length ? this._devices.map((e) => P`<option value=${e.device_id} ?selected=${e.device_id === this._device}>
                  ${e.online ? "●" : "○"} ${e.name}
                </option>`) : P`<option value="">– kein Display angemeldet –</option>`}
        </select>
        <button ?disabled=${!e || this._previewBusy || !this._analysis} @click=${() => this._schedulePreview(0)}>
          Neu laden
        </button>
      </div>
      ${e ? P`<p class="hint">
            ${e.model} · ${e.width}×${e.height} px · Dichte ${e.density} · App ${e.app_version}
            ${e.online ? "" : " · nicht verbunden"}
          </p>` : P`<p class="hint">Displays erscheinen hier, sobald HA Panel ab Version 0.8 mit HA verbunden ist.</p>`}
      ${this._previewError ? P`<div class="msg error">${this._previewError}</div>` : I}
      <div class="shot ${this._previewBusy || this._previewStale ? "stale" : ""}">
        ${t ? P`<img src=${t.url} alt="Echtbild vom Display" style="aspect-ratio:${t.width}/${t.height}" />` : P`<div class="empty">${this._previewBusy ? "Display rendert …" : "Noch kein Bild"}</div>`}
        ${this._previewBusy ? P`<div class="spinner">Display rendert …</div>` : I}
      </div>
      ${t ? P`<p class="hint">
            Entwurf, Ansicht ${t.view + 1}, volle Höhe · gerendert in ${(t.ms / 1e3).toFixed(1)} s · vor ${n} s
            ${this._previewStale && !this._previewBusy ? " · wird aktualisiert" : ""}
          </p>` : I}
      <div class="row wrap">
        <button ?disabled=${!e || this._galleryBusy || !this._analysis} @click=${() => this._loadGallery(!1)}>
          Pop-ups dieser Ansicht
        </button>
        <button ?disabled=${!e || this._galleryBusy || !this._analysis} @click=${() => this._loadGallery(!0)}>
          Alle Ansichten
        </button>
        ${this._galleryBusy ? P`<span class="hint">Display rendert ${this._gallery.length + 1}. Bild …</span>` : I}
      </div>
      ${this._gallery.map((e) => P`<div class="gallery-item">
          <p class="hint"><b>${e.label}</b></p>
          ${e.url ? P`<img src=${e.url} alt=${e.label} style="aspect-ratio:${e.width}/${e.height}" />` : I}
        </div>`)}
    </section>`;
	}
	_head() {
		let e = this._analysis;
		return P`<div class="toolbar">
      ${this.narrow ? P`<button class="icon" @click=${this._toggleMenu} title="Menü">☰</button>` : I}
      <h1>Panel-Builder</h1>
      <span class="tabs-top">
        <button class="small ${this._tab === "build" ? "primary" : ""}" @click=${() => this._tab = "build"}>Bauen</button>
        <button class="small ${this._tab === "check" ? "primary" : ""}" @click=${() => this._tab = "check"}>Prüfen</button>
      </span>
      ${e && this._tab === "check" ? P`<span class="ver">geprüft gegen HA Panel ${e.app_version}</span>` : I}
    </div>`;
	}
	render() {
		if (this._tab === "build") return P`${this._head()}
        <div class="content"><hapanel-editor .hass=${this.hass} .narrow=${this.narrow}></hapanel-editor></div>`;
		let e = this._analysis, t = this._views(), n = t.find((e) => e.path[1] === this._viewIdx) ?? t[0], r = this._changeCount();
		return P`
      ${this._head()}
      <div class="content">
        <section class="card-box">
          <div class="row">
            <select
              .value=${this._selected}
              @change=${(e) => {
			this._selected = e.target.value, this._analysis = void 0, this._preview = void 0;
		}}
            >
              <option value="" ?selected=${!this._selected}>– Dashboard auswählen –</option>
              ${this._dashboards.map((e) => P`<option value=${e.url_path} ?selected=${e.url_path === this._selected}>
                  ${e.title} (${e.url_path})
                </option>`)}
            </select>
            <button class="primary" ?disabled=${!this._selected || this._busy} @click=${() => this._analyze()}>
              ${e ? "Neu prüfen" : "Prüfen"}
            </button>
          </div>
          ${e ? P`<div class="chips">
                <span class="chip">${e.summary.cards} Karten</span>
                ${[
			"ok",
			"partial",
			"superfluous",
			"unsupported"
		].map((t) => P`<span class="chip"><span class="dot ${t}"></span>${e.summary.cards_by_level[t]} ${X[t]}</span>`)}
                <span class="chip">${r} Änderung(en) markiert</span>
                <button class="small" @click=${() => this._setAll("superfluous", !0)}>Überflüssiges markieren</button>
                <button class="small" @click=${() => this._setAll("all", !1)}>Keine</button>
              </div>` : P`<p class="hint">
                Zeigt das Dashboard so, wie es aufgebaut ist, markiert was HA Panel nicht darstellen kann, und holt
                ein Echtbild vom Display.
              </p>`}
        </section>

        ${this._message ? P`<div class="msg ${this._message.kind}">${this._message.text}</div>` : I}

        ${e && n ? P`<div class="main">
              <div class="left">
                <section class="card-box">
                  <div class="row">
                    <button class="small ${this._mode === "ha" ? "primary" : ""}" @click=${() => this._mode = "ha"}>HA-Dashboard</button>
                    <button class="small ${this._mode === "schema" ? "primary" : ""}" @click=${() => this._mode = "schema"}>Schema</button>
                    ${this._mode === "ha" ? P`<button
                            class="small ${this._interactive ? "primary" : ""}"
                            title="Aus: Antippen wählt die Karte aus und löst nichts aus. Im HA-Bearbeitungsmodus wirkt das Antippen immer wie gewohnt."
                            @click=${() => {
			this._interactive = !this._interactive;
		}}
                          >
                            Bedienen: ${this._interactive ? "an" : "aus"}
                          </button>
                          <span class="hint">Prüfen: Antippen wählt aus, nichts wird ausgelöst. Ansichten wechseln und Bearbeiten über die HA-Kopfleiste; im Bearbeitungsmodus reagiert das Dashboard normal.</span>` : I}
                  </div>
                  ${this._mode === "ha" ? P`${this._layerMsg ? P`<div class="msg info">${this._layerMsg}</div>` : I}
                        ${(() => {
			let e = this._frameSize();
			return P`<div class="frame-wrap" style="width:${e.w * e.s}px;height:${e.h * e.s}px">
                            <iframe
                              class="ha"
                              src=${this._frameUrl || this._frameSrc()}
                              style="width:${e.w}px;height:${e.h}px;transform:scale(${e.s})"
                              title="HA-Dashboard"
                            ></iframe>
                            <div class="marks" style="clip-path:inset(${Y * e.s}px 0 0 0)"></div>
                            ${this._interactive || this._haEdit ? I : P`<div
                                  class="shield"
                                  style="top:${Y * e.s}px"
                                  @pointerdown=${(e) => this._shieldDown(e)}
                                  @pointermove=${(t) => this._shieldMove(t, e.s)}
                                  @pointerup=${(t) => this._shieldUp(t, e.s)}
                                  @wheel=${(t) => this._shieldWheel(t, e.s)}
                                  @pointerleave=${() => this._setHover(void 0)}
                                ></div>`}
                            ${this._renderHover()}
                          </div>`;
		})()}` : P`<div class="tabs">
                    ${t.map((e) => {
			let t = this._get(e.path) ?? {};
			return P`<button
                        class="tab ${e === n ? "active" : ""}"
                        @click=${() => {
				this._viewIdx = e.path[1], this._sel = void 0, this._schedulePreview(0);
			}}
                      >
                        <span class="dot ${e.level}"></span>${t.title ?? t.path ?? `Ansicht ${e.path[1] + 1}`}${t.subview ? P`<span class="sub">Unteransicht</span>` : I}
                      </button>`;
		})}
                  </div>
                  <div class="dash">${this._renderView(n)}</div>`}
                  <div class="legend">
                    ${[
			"ok",
			"partial",
			"superfluous",
			"unsupported"
		].map((e) => P`<span><span class="dot ${e}"></span>${X[e]}</span>`)}
                    <span><span class="removed-sample"></span>wird entfernt</span>
                    <span><span class="replaced-sample"></span>wird als Kachel dargestellt</span>
                  </div>
                </section>
                <section class="card-box">${this._renderDetail()} ${this._renderGeneral(n)}</section>
              </div>
              <div class="right">${this._renderPreview()}</div>
            </div>

            <section class="card-box">
              <h2>Anwenden</h2>
              <p class="hint">${r} Änderung(en) ausgewählt. Vor dem Speichern wird eine Sicherung angelegt.</p>
              <div class="row wrap">
                <button class="primary" ?disabled=${!r || this._busy} @click=${this._applyInPlace}>
                  In diesem Dashboard speichern
                </button>
                <input
                  placeholder="Titel"
                  .value=${this._newTitle}
                  @input=${(e) => this._newTitle = e.target.value}
                />
                <input
                  placeholder="url-pfad (z. B. panel-kueche)"
                  .value=${this._newPath}
                  @input=${(e) => this._newPath = e.target.value}
                />
                <button ?disabled=${!this._newPath || this._busy} @click=${this._saveAsNew}>Als neues Dashboard</button>
              </div>
            </section>

            <section class="card-box">
              <h2>Sicherungen</h2>
              ${this._backups.length ? P`<ul class="backups">
                    ${this._backups.map((e) => P`<li>
                        <span>${this._date(e.created)} · ${e.reason}</span>
                        <button ?disabled=${this._busy} @click=${() => this._restore(e)}>Wiederherstellen</button>
                      </li>`)}
                  </ul>` : P`<p class="hint">Noch keine Sicherung für dieses Dashboard.</p>`}
            </section>` : I}
      </div>
    `;
	}
};
J = $, J.properties = {
	_mode: { state: !0 },
	_tab: { state: !0 },
	_interactive: { state: !0 },
	_haEdit: { state: !0 },
	_hover: { state: !0 },
	_layerMsg: { state: !0 },
	_gallery: { state: !0 },
	_galleryBusy: { state: !0 },
	hass: { attribute: !1 },
	narrow: { type: Boolean },
	panel: { attribute: !1 },
	_dashboards: { state: !0 },
	_selected: { state: !0 },
	_analysis: { state: !0 },
	_choice: { state: !0 },
	_busy: { state: !0 },
	_message: { state: !0 },
	_backups: { state: !0 },
	_newTitle: { state: !0 },
	_newPath: { state: !0 },
	_devices: { state: !0 },
	_device: { state: !0 },
	_viewIdx: { state: !0 },
	_sel: { state: !0 },
	_preview: { state: !0 },
	_previewBusy: { state: !0 },
	_previewError: { state: !0 },
	_previewStale: { state: !0 }
}, J.styles = o`
    .frame-wrap { overflow: hidden; margin-top: 8px; position: relative; }
    .marks { position: absolute; inset: 0; pointer-events: none; }
    .hover-tip {
      position: fixed; z-index: 10; max-width: 320px; pointer-events: none; padding: 8px 10px; border-radius: 10px; font-size: 12px;
      background: var(--card-background-color, #222); color: var(--primary-text-color, #eee); box-shadow: 0 4px 16px rgba(0,0,0,.35);
      border: 1px solid var(--divider-color, #444);
    }
    .hover-tip .tip-head { display: flex; gap: 6px; align-items: center; margin-bottom: 4px; }
    .hover-tip .tip-note { opacity: .8; margin: 2px 0; }
    .hover-tip ul { margin: 4px 0 0; padding: 0; list-style: none; }
    .hover-tip li { display: flex; gap: 6px; align-items: baseline; margin: 2px 0; }
    .hover-tip li .dot { flex: none; transform: translateY(-1px); }
    .shield { position: absolute; left: 0; right: 0; bottom: 0; cursor: pointer; touch-action: none; }
    iframe.ha { display: block; transform-origin: 0 0; border: 1px solid var(--divider-color, #444); border-radius: 12px; background: var(--primary-background-color, #111); }
    .replaced-sample { display: inline-block; width: 14px; height: 10px; border: 2px dashed #f44336; border-radius: 3px; margin-right: 4px; vertical-align: middle; }
    .gallery-item img { width: 100%; border-radius: 8px; border: 1px solid var(--divider-color, #444); }
    :host {
      display: block;
      min-height: 100vh;
      background: var(--primary-background-color);
      color: var(--primary-text-color);
      font-family: var(--ha-font-family-body, Roboto, sans-serif);
      --ok: var(--success-color, #4caf50);
      --partial: var(--warning-color, #ff9800);
      --superfluous: var(--disabled-color, #9e9e9e);
      --unsupported: var(--error-color, #f44336);
    }
    .tabs-top { display: inline-flex; gap: 6px; margin-left: 12px; }
    .toolbar {
      display: flex;
      align-items: center;
      gap: 12px;
      height: var(--header-height, 56px);
      padding: 0 16px;
      background: var(--app-header-background-color, var(--primary-color));
      color: var(--app-header-text-color, #fff);
    }
    h1 { font-size: 20px; font-weight: 400; margin: 0; }
    .ver { margin-left: auto; font-size: 12px; opacity: 0.8; }
    .content { max-width: 1400px; margin: 0 auto; padding: 16px; display: flex; flex-direction: column; gap: 16px; }
    .card-box {
      background: var(--card-background-color);
      border-radius: var(--ha-card-border-radius, 12px);
      border: 1px solid var(--divider-color);
      padding: 16px;
    }
    h2 { margin: 0 0 12px; font-size: 18px; font-weight: 500; }
    .row { display: flex; gap: 8px; align-items: center; }
    .row.wrap { flex-wrap: wrap; }
    select, input:not([type]) {
      flex: 1; min-width: 160px; padding: 8px; border-radius: 6px;
      border: 1px solid var(--divider-color); background: var(--secondary-background-color);
      color: var(--primary-text-color); font-size: 14px;
    }
    button {
      padding: 8px 14px; border-radius: 6px; border: 1px solid var(--divider-color);
      background: var(--secondary-background-color); color: var(--primary-text-color); cursor: pointer; font-size: 14px;
    }
    button.small { padding: 4px 10px; font-size: 13px; }
    button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
    button:disabled { opacity: 0.5; cursor: default; }
    button.icon { background: none; border: none; color: inherit; font-size: 20px; padding: 4px 8px; }
    button.icon.small { font-size: 14px; margin-left: auto; }
    .hint { color: var(--secondary-text-color); font-size: 13px; margin: 8px 0 0; }
    .msg { padding: 10px 14px; border-radius: 8px; }
    .msg.ok { background: rgba(76, 175, 80, 0.15); }
    .msg.error { background: rgba(244, 67, 54, 0.15); margin-top: 8px; }
    .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; align-items: center; }
    .chip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 12px; font-size: 13px; background: var(--secondary-background-color); }
    .dot { width: 9px; height: 9px; border-radius: 50%; flex: none; display: inline-block; }
    .dot.ok, .tag.ok { background: var(--ok); }
    .dot.partial, .tag.partial { background: var(--partial); }
    .dot.superfluous, .tag.superfluous { background: var(--superfluous); }
    .dot.unsupported, .tag.unsupported { background: var(--unsupported); }
    .tag { color: #fff; font-size: 11px; padding: 2px 8px; border-radius: 10px; white-space: nowrap; }

    .main { display: grid; grid-template-columns: minmax(0, 1fr) 380px; gap: 16px; align-items: start; }
    .left { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
    .right { position: sticky; top: 8px; }
    @media (max-width: 1000px) { .main { grid-template-columns: 1fr; } .right { position: static; } }

    .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .tab { display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 16px; font-size: 13px; }
    .tab.active { border-color: var(--primary-color); color: var(--primary-color); font-weight: 500; }
    .tab .sub { font-size: 10px; opacity: 0.7; }
    .viewhint { font-size: 11px; color: var(--secondary-text-color); margin-bottom: 8px; }
    .dash { background: var(--primary-background-color); border-radius: 12px; padding: 10px; max-width: 520px; margin: 0 auto; }
    .badges { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin: 4px 0 8px; }
    .pill { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 14px; font-size: 12px; cursor: pointer;
      background: var(--card-background-color); border: 1px solid var(--divider-color); }
    .headercard { margin-bottom: 8px; }
    .sections { display: grid; gap: 8px; }
    .section { border-radius: 8px; }
    .section.selected { outline: 2px solid var(--primary-color); }
    .shead { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--secondary-text-color); margin: 4px 0; cursor: pointer; }
    .grid { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); grid-auto-rows: minmax(30px, auto); gap: 5px; }
    .card {
      position: relative; box-sizing: border-box; min-height: 30px; border-radius: 8px; padding: 5px 7px; cursor: pointer; font-size: 11px;
      background: var(--card-background-color); border: 1px solid var(--divider-color); border-left: 4px solid var(--ok); overflow: hidden;
    }
    .card.lvl-partial { border-left-color: var(--partial); }
    .card.lvl-superfluous { border-left-color: var(--superfluous); }
    .card.lvl-unsupported { border-left-color: var(--unsupported); background: rgba(244, 67, 54, 0.08); }
    .card.selected, .pill.selected { outline: 2px solid var(--primary-color); }
    .card.removed, .pill.removed { opacity: 0.45; background-image: repeating-linear-gradient(135deg, transparent 0 6px, rgba(127,127,127,.15) 6px 12px); }
    .card.removed .clabel { text-decoration: line-through; }
    .ctitle { display: flex; align-items: center; gap: 5px; min-width: 0; }
    .clabel { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; min-width: 0; }
    .badge { font-size: 10px; padding: 0 5px; border-radius: 8px; background: var(--secondary-background-color); color: var(--secondary-text-color); flex: none; }
    .stack { display: flex; gap: 4px; margin-top: 4px; }
    .stack.v { flex-direction: column; }
    .stack.h > * { flex: 1; min-width: 0; }
    .stack.g { display: grid; }
    .footer, .popups, .general { margin-top: 12px; }
    .flabel { font-size: 11px; color: var(--secondary-text-color); margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.04em; }
    .popup { border: 1px dashed var(--divider-color); padding: 6px; margin-bottom: 8px; }
    .legend { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 10px; font-size: 11px; color: var(--secondary-text-color); }
    .legend span { display: inline-flex; align-items: center; gap: 4px; }
    .removed-sample { width: 14px; height: 9px; border-radius: 2px; background-image: repeating-linear-gradient(135deg, transparent 0 3px, rgba(127,127,127,.5) 3px 6px); }

    .detail .dhead { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .detail code { font-size: 11px; color: var(--secondary-text-color); }
    ul { list-style: none; margin: 6px 0; padding: 0; }
    li.finding { padding: 3px 0; font-size: 13px; }
    li.finding label { display: flex; gap: 8px; align-items: flex-start; }
    li.finding .dot { margin-top: 5px; }
    .nobox { width: 13px; flex: none; }

    .preview .shot { position: relative; margin-top: 10px; background: #000; border-radius: 10px; overflow: hidden; }
    .preview .shot img { display: block; width: 100%; height: auto; }
    .preview .shot.stale img { opacity: 0.55; }
    .preview .empty { aspect-ratio: 1 / 2; display: flex; align-items: center; justify-content: center; color: #aaa; font-size: 13px; }
    .preview .spinner { position: absolute; top: 10px; left: 50%; transform: translateX(-50%); background: rgba(0,0,0,.7); color: #fff;
      padding: 4px 12px; border-radius: 12px; font-size: 12px; }
    .backups li { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 4px 0; }
  `, customElements.get("hapanel-builder") || customElements.define("hapanel-builder", $);
