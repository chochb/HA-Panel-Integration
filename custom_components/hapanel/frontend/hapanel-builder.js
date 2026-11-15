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
})(e) : e, { is: l, defineProperty: u, getOwnPropertyDescriptor: d, getOwnPropertyNames: ee, getOwnPropertySymbols: te, getPrototypeOf: ne } = Object, f = globalThis, p = f.trustedTypes, re = p ? p.emptyScript : "", ie = f.reactiveElementPolyfillSupport, m = (e, t) => e, h = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? re : null;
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
}, ae = (e, t) => !l(e, t), g = {
	attribute: !0,
	type: String,
	converter: h,
	reflect: !1,
	useDefault: !1,
	hasChanged: ae
};
Symbol.metadata ??= Symbol("metadata"), f.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var _ = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = g) {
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
		return this.elementProperties.get(e) ?? g;
	}
	static _$Ei() {
		if (this.hasOwnProperty(m("elementProperties"))) return;
		let e = ne(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(m("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(m("properties"))) {
			let e = this.properties, t = [...ee(e), ...te(e)];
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
			let i = (n.converter?.toAttribute === void 0 ? h : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? h : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? ae)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
_.elementStyles = [], _.shadowRootOptions = { mode: "open" }, _[m("elementProperties")] = /* @__PURE__ */ new Map(), _[m("finalized")] = /* @__PURE__ */ new Map(), ie?.({ ReactiveElement: _ }), (f.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/lit-html/lit-html.js
var v = globalThis, y = (e) => e, b = v.trustedTypes, x = b ? b.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, S = "$lit$", C = `lit$${Math.random().toFixed(9).slice(2)}$`, oe = "?" + C, se = `<${oe}>`, w = document, T = () => w.createComment(""), E = (e) => e === null || typeof e != "object" && typeof e != "function", D = Array.isArray, ce = (e) => D(e) || typeof e?.[Symbol.iterator] == "function", O = "[ 	\n\f\r]", k = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, A = /-->/g, j = />/g, M = RegExp(`>|${O}(?:([^\\s"'>=/]+)(${O}*=${O}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), le = /'/g, ue = /"/g, de = /^(?:script|style|textarea|title)$/i, N = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), P = Symbol.for("lit-noChange"), F = Symbol.for("lit-nothing"), I = /* @__PURE__ */ new WeakMap(), L = w.createTreeWalker(w, 129);
function R(e, t) {
	if (!D(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return x === void 0 ? t : x.createHTML(t);
}
var fe = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = k;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === k ? c[1] === "!--" ? o = A : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = M) : (de.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = M) : o = j : o === M ? c[0] === ">" ? (o = i ?? k, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? M : c[3] === "\"" ? ue : le) : o === ue || o === le ? o = M : o === A || o === j ? o = k : (o = M, i = void 0);
		let d = o === M && e[t + 1].startsWith("/>") ? " " : "";
		a += o === k ? n + se : l >= 0 ? (r.push(s), n.slice(0, l) + S + n.slice(l) + C + d) : n + C + (l === -2 ? t : d);
	}
	return [R(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, z = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = fe(t, n);
		if (this.el = e.createElement(l, r), L.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = L.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(S)) {
					let t = u[o++], n = i.getAttribute(e).split(C), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? me : r[1] === "?" ? he : r[1] === "@" ? ge : H
					}), i.removeAttribute(e);
				} else e.startsWith(C) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (de.test(i.tagName)) {
					let e = i.textContent.split(C), t = e.length - 1;
					if (t > 0) {
						i.textContent = b ? b.emptyScript : "";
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
function B(e, t, n = e, r) {
	if (t === P) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = E(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = B(e, i._$AS(e, t.values), i, r)), t;
}
var pe = class {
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
				s.type === 2 ? t = new V(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new _e(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = L.nextNode(), a++);
		}
		return L.currentNode = w, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, V = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = F, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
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
		e = B(this, e, t), E(e) ? e === F || e == null || e === "" ? (this._$AH !== F && this._$AR(), this._$AH = F) : e !== this._$AH && e !== P && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? ce(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== F && E(this._$AH) ? this._$AA.nextSibling.data = e : this.T(w.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = z.createElement(R(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new pe(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = I.get(e.strings);
		return t === void 0 && I.set(e.strings, t = new z(e)), t;
	}
	k(t) {
		D(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(T()), this.O(T()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = y(e).nextSibling;
			y(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, H = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = F, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = F;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = B(this, e, t, 0), a = !E(e) || e !== this._$AH && e !== P, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = B(this, r[n + o], t, o), s === P && (s = this._$AH[o]), a ||= !E(s) || s !== this._$AH[o], s === F ? e = F : e !== F && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === F ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, me = class extends H {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === F ? void 0 : e;
	}
}, he = class extends H {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== F);
	}
}, ge = class extends H {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = B(this, e, t, 0) ?? F) === P) return;
		let n = this._$AH, r = e === F && n !== F || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== F && (n === F || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, _e = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		B(this, e);
	}
}, ve = v.litHtmlPolyfillSupport;
ve?.(z, V), (v.litHtmlVersions ??= []).push("3.3.3");
var ye = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new V(t.insertBefore(T(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, U = globalThis, W = class extends _ {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = ye(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return P;
	}
};
W._$litElement$ = !0, W.finalized = !0, U.litElementHydrateSupport?.({ LitElement: W });
var be = U.litElementPolyfillSupport;
be?.({ LitElement: W }), (U.litElementVersions ??= []).push("4.2.2");
// src/checklist.ts
var G, K = {
	unsupported: {
		text: "Fehler",
		cls: "err",
		order: 0
	},
	partial: {
		text: "Warnung",
		cls: "warn",
		order: 1
	},
	superfluous: {
		text: "Hinweis",
		cls: "info",
		order: 2
	},
	ok: {
		text: "ok",
		cls: "ok",
		order: 3
	}
}, q = (e) => `${e.where}|${e.message}`;
function J(e, t, n = [], r = 0) {
	if (!e || r > 30) return n;
	let i = [];
	e.shadowRoot && i.push(e.shadowRoot), i.push(...Array.from(e.children ?? []));
	for (let e of i) e.localName === t && n.push(e), J(e, t, n, r + 1);
	return n;
}
function xe(e, t) {
	if (t.length === 3) {
		let n = J(e, "hui-section").find((e) => (Array.isArray(e.path) ? e.path[e.path.length - 1] : e.index) === t[1]);
		return (n ? J(n, "hui-grid-section")[0] : void 0)?.cards?.[t[2]];
	}
	return (J(e, "hui-masonry-view")[0] ?? J(e, "hui-panel-view")[0])?.cards?.[t[1]];
}
var Y = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e)), Se = class extends W {
	constructor() {
		super(), this.deviceId = "", this._choice = {}, this._busy = !1, this._showInfo = !0, this._showIgnored = !1;
	}
	connectedCallback() {
		super.connectedCallback(), this._subscribe();
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._unsub?.(), this._unsub = void 0;
	}
	updated(e) {
		e.has("deviceId") && this.deviceId && this.hass && (this._choice = {}, this._load()), e.has("hass") && !this._unsub && this._subscribe();
	}
	async _subscribe() {
		if (this.hass && !this._unsub) try {
			this._unsub = await this.hass.connection.subscribeEvents((e) => {
				e?.data?.url_path && e.data.url_path === this._report?.dashboard && (this._timer && clearTimeout(this._timer), this._timer = window.setTimeout(() => void this._load(), 1200));
			}, "lovelace_updated");
		} catch {}
	}
	async _load(e = !1) {
		try {
			this._report = await this.hass.callWS({
				type: "hapanel/report",
				device_id: this.deviceId,
				refresh: e
			});
		} catch (e) {
			this._msg = {
				kind: "error",
				text: `Prüfliste konnte nicht geladen werden: ${Y(e)}`
			};
		}
	}
	_rows() {
		let e = [], t = this._report?.analysis?.tree;
		if (!t) return e;
		let n = (t, r) => {
			for (let n of t.findings) n.level !== "ok" && e.push({
				view: r,
				node: t,
				f: n,
				key: q(n)
			});
			t.children.forEach((e) => n(e, r));
		};
		for (let n of t.findings) n.level !== "ok" && e.push({
			view: "Dashboard",
			node: t,
			f: n,
			key: q(n)
		});
		return t.children.forEach((e) => n(e, e.label)), e;
	}
	_actions(e) {
		let t = [["", "– keine –"]];
		return e.target && e.replacement && t.push(["replace", "Als Kachel darstellen"]), e.target && t.push(["remove", "Entfernen"]), t.push(["ignore", "Ignorieren"]), t;
	}
	_pending() {
		return this._rows().filter((e) => this._choice[e.key]);
	}
	async _apply() {
		let e = this._report, t = this._pending();
		if (!e || !t.length) return;
		let n = t.filter((e) => this._choice[e.key] === "replace" || this._choice[e.key] === "remove");
		if (!n.length || confirm(`${n.length} Änderung(en) am Dashboard „${e.title}“ speichern?\nVorher wird eine Sicherung angelegt.`)) {
			this._busy = !0;
			try {
				let r = t.filter((e) => this._choice[e.key] === "ignore").map((e) => e.key);
				r.length && await this.hass.callWS({
					type: "hapanel/ignore",
					url_path: e.dashboard,
					keys: r,
					ignored: !0
				}), n.length && await this.hass.callWS({
					type: "hapanel/fix",
					url_path: e.dashboard,
					remove: n.filter((e) => this._choice[e.key] === "remove").map((e) => e.f.target),
					replace: n.filter((e) => this._choice[e.key] === "replace").map((e) => ({
						path: e.f.target,
						card: e.f.replacement
					}))
				}), this._choice = {}, this._msg = {
					kind: "ok",
					text: `${t.length} Aktion(en) ausgeführt${n.length ? " (Sicherung angelegt)" : ""}.`
				}, await this._load(!0);
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Anwenden fehlgeschlagen: ${Y(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	_openEditor(e) {
		let t = this._report;
		if (!t) return;
		let n = e.path, r = n[0] === "views" && typeof n[1] == "number" ? n[1] : 0, i;
		n[0] === "views" && n[2] === "sections" && n[4] === "cards" && typeof n[3] == "number" && typeof n[5] == "number" ? i = [
			r,
			n[3],
			n[5]
		] : n[0] === "views" && n[2] === "cards" && typeof n[3] == "number" && (i = [r, n[3]]);
		let a = window.open(`/${t.dashboard}/${r}?edit=1`, "_blank");
		if (!a || !i) return;
		let o = 0, s = window.setInterval(() => {
			if (++o > 40) clearInterval(s);
			else try {
				let e = J(a.document, "hui-root")[0];
				if (!e?.lovelace?.editMode) return;
				let t = xe(e, i);
				if (!t) return;
				clearInterval(s), (t.firstElementChild ?? t).scrollIntoView?.({ block: "center" }), t.dispatchEvent(new a.CustomEvent("ll-edit-card", {
					detail: { path: i },
					bubbles: !0,
					composed: !0
				}));
			} catch {}
		}, 500);
	}
	async _unignore(e) {
		let t = this._report;
		if (t) try {
			await this.hass.callWS({
				type: "hapanel/ignore",
				url_path: t.dashboard,
				keys: e,
				ignored: !1
			}), await this._load(!0);
		} catch (e) {
			this._msg = {
				kind: "error",
				text: Y(e)
			};
		}
	}
	_row(e, t) {
		let n = K[e.f.level];
		return N`<div class="row ${n.cls} ${t ? "ignored" : ""}">
      <span class="chip ${n.cls}">${n.text}</span>
      <div class="txt">
        <div class="lbl">${e.node.label}</div>
        <div class="message">${e.f.message}</div>
      </div>
      <button class="small" title="Im HA-Editor öffnen (neuer Tab)" @click=${() => this._openEditor(e.node)}>✎ Editor</button>
      ${t ? N`<button class="small" @click=${() => this._unignore([e.key])}>Wieder anzeigen</button>` : N`<select
            .value=${this._choice[e.key] ?? ""}
            @change=${(t) => this._choice = {
			...this._choice,
			[e.key]: t.target.value
		}}
          >
            ${this._actions(e.f).map(([t, n]) => N`<option value=${t} ?selected=${(this._choice[e.key] ?? "") === t}>${n}</option>`)}
          </select>`}
    </div>`;
	}
	render() {
		let e = this._report;
		if (!e) return N`<div class="hint">Lädt …</div>`;
		if (e.error) return N`<div class="msg error">${e.error}</div>`;
		let t = new Set(e.ignored), n = this._rows().sort((e, t) => K[e.f.level].order - K[t.f.level].order), r = n.filter((e) => !t.has(e.key) && (this._showInfo || e.f.level !== "superfluous")), i = n.filter((e) => t.has(e.key)), a = (e) => n.filter((n) => !t.has(n.key) && n.f.level === e).length, o = [...new Set(r.map((e) => e.view))], s = this._pending().length;
		return N`
      <div class="head">
        <span class="chip err">${a("unsupported")} Fehler</span>
        <span class="chip warn">${a("partial")} Warnungen</span>
        <span class="chip info">${a("superfluous")} Hinweise</span>
        <span class="meta">„${e.title}“ · geprüft gegen HA Panel ${e.analysis?.app_version} · ${e.checked ? new Date(e.checked).toLocaleString() : ""}</span>
        <span class="spacer"></span>
        <label><input type="checkbox" .checked=${this._showInfo} @change=${(e) => this._showInfo = e.target.checked} /> Hinweise zeigen</label>
        <button class="small" ?disabled=${this._busy} @click=${() => this._load(!0)}>Neu prüfen</button>
        <button class="primary" ?disabled=${this._busy || !s} @click=${this._apply}>${s ? `${s} Aktion(en) anwenden` : "Anwenden"}</button>
      </div>
      ${this._msg ? N`<div class="msg ${this._msg.kind}" @click=${() => this._msg = void 0}>${this._msg.text}</div>` : F}
      ${r.length ? o.map((e) => N`<section class="group">
              <h3>${e}</h3>
              ${r.filter((t) => t.view === e).map((e) => this._row(e, !1))}
            </section>`) : N`<div class="msg ok">Keine offenen Befunde.</div>`}
      ${i.length ? N`<section class="group">
            <h3 class="toggle" @click=${() => this._showIgnored = !this._showIgnored}>${this._showIgnored ? "▾" : "▸"} Ignoriert (${i.length})</h3>
            ${this._showIgnored ? N`${i.map((e) => this._row(e, !0))}
                  <button class="small" @click=${() => this._unignore(i.map((e) => e.key))}>Alle wieder anzeigen</button>` : F}
          </section>` : F}
    `;
	}
};
G = Se, G.properties = {
	hass: { attribute: !1 },
	deviceId: { type: String },
	_report: { state: !0 },
	_choice: { state: !0 },
	_busy: { state: !0 },
	_msg: { state: !0 },
	_showInfo: { state: !0 },
	_showIgnored: { state: !0 }
}, G.styles = o`
    :host { display: block; max-width: 1000px; }
    .head { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; position: sticky; top: 0; z-index: 1;
      background: var(--primary-background-color); padding: 6px 0; }
    .meta { opacity: 0.7; font-size: 12px; }
    .spacer { flex: 1; }
    .group { margin: 12px 0; }
    h3 { font-size: 14px; font-weight: 600; margin: 0 0 6px; opacity: 0.85; }
    h3.toggle { cursor: pointer; }
    .row { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 10px; margin-bottom: 6px;
      background: var(--card-background-color, #1c1c1c); border: 1px solid var(--divider-color, #333); }
    .row.ignored { opacity: 0.55; }
    .txt { flex: 1; min-width: 0; }
    .lbl { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .message { font-size: 12px; opacity: 0.85; }
    .chip { font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 10px; white-space: nowrap; color: #fff; }
    .chip.err { background: var(--error-color, #f44336); }
    .chip.warn { background: var(--warning-color, #ff9800); }
    .chip.info { background: var(--disabled-color, #757575); }
    .hint { opacity: 0.7; font-size: 13px; padding: 12px 0; }
    .msg { padding: 8px 10px; border-radius: 8px; margin: 6px 0; cursor: pointer; font-size: 13px; }
    .msg.error { background: rgba(244, 67, 54, 0.18); }
    .msg.ok { background: rgba(76, 175, 80, 0.18); }
    button, select {
      font: inherit; font-size: 13px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 8px; padding: 6px 10px; cursor: pointer;
    }
    button:disabled { opacity: 0.45; cursor: default; }
    button.primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button.small { padding: 4px 8px; font-size: 12px; }
    label { font-size: 13px; }
  `, customElements.get("hapanel-checklist") || customElements.define("hapanel-checklist", Se);
// src/hapanel-builder.ts
var X;
function Z(e, t) {
	for (let n of e ?? []) n && typeof n == "object" && (n.type === "custom:bubble-card" && n.card_type === "pop-up" && typeof n.hash == "string" && t.push(n.hash.replace(/^#/, "")), Array.isArray(n.cards) && Z(n.cards, t), n.card && typeof n.card == "object" && Z([n.card], t));
}
var Ce = "\n  .header, .toolbar { display: none !important; }\n  #view, hui-view-container { padding-top: 0 !important; margin-top: 0 !important; }\n  :host { --header-height: 0px !important; }\n", Q = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e));
function we(e, t, n = 0) {
	if (n > 30 || !e) return;
	let r = [];
	e.shadowRoot && r.push(e.shadowRoot), r.push(...Array.from(e.children ?? []));
	for (let e of r) {
		if (e.localName === t) return e;
		let r = we(e, t, n + 1);
		if (r) return r;
	}
}
var $ = class extends W {
	constructor() {
		super(), this._started = !1, this._shotAgain = !1, this._devices = [], this._deviceId = "", this._src = "", this._outside = !1, this._sync = !0, this._busy = !1, this._loc = "", this._tab = "compare", this._views = [];
	}
	updated() {
		this.hass && !this._started && (this._started = !0, this._init());
	}
	connectedCallback() {
		super.connectedCallback(), this._poll = window.setInterval(() => this._watch(), 500);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._poll && clearInterval(this._poll), this._shotTimer && clearTimeout(this._shotTimer), this._started = !1;
	}
	async _init() {
		try {
			this._devices = await this.hass.callWS({ type: "hapanel/devices" });
			let e = "";
			try {
				e = localStorage.getItem("hapanel-compare-device") ?? "";
			} catch {}
			let t = this._devices.find((t) => t.device_id === e) ?? this._devices.find((e) => e.online) ?? this._devices[0];
			t && this._select(t.device_id);
		} catch (e) {
			this._err = `Displays konnten nicht geladen werden: ${Q(e)}`;
		}
	}
	_dev() {
		return this._devices.find((e) => e.device_id === this._deviceId);
	}
	_dash(e) {
		return e?.target || e?.dashboard || "";
	}
	_select(e) {
		this._deviceId = e;
		try {
			localStorage.setItem("hapanel-compare-device", e);
		} catch {}
		this._shot = void 0, this._err = void 0, this._loc = "", this._home(), this._scheduleShot(300);
	}
	_setTab(e) {
		this._tab = e, e === "compare" && (this._loc = "", this._hooked = void 0, this._home(), this._scheduleShot(300));
	}
	async _loadViews() {
		let e = this._dash(this._dev());
		if (this._views = [], e) try {
			let t = await this.hass.callWS({
				type: "lovelace/config",
				url_path: e
			});
			this._views = (t?.views ?? []).map((e, t) => {
				let n = [];
				Z(e.cards ?? [], n);
				for (let t of e.sections ?? []) Z(t.cards ?? [], n);
				return e.header?.card && Z([e.header.card], n), {
					idx: t,
					title: e.title || e.path || `Ansicht ${t + 1}`,
					path: e.path ?? String(t),
					subview: !!e.subview,
					popups: [...new Set(n)]
				};
			});
		} catch {}
	}
	_go(e, t = "") {
		let n = this._frame()?.contentWindow, r = this._dash(this._dev());
		if (n && r) try {
			let i = `/${r}/${e}`;
			n.location.pathname !== i && (n.history.pushState(null, "", i), n.dispatchEvent(new n.CustomEvent("location-changed", { detail: { replace: !1 } }))), t ? n.location.hash = `#${t}` : n.location.hash && n.history.pushState(null, "", i), !t && n.location.hash === "" && n.dispatchEvent(new n.HashChangeEvent("hashchange"));
		} catch {}
	}
	_curView() {
		let e = this._loc.split("#")[0].split("/")[2] ?? "";
		return this._views.find((t) => t.path === e) ?? this._views.find((t) => String(t.idx) === e) ?? this._views[0];
	}
	_home() {
		this._loadViews();
		let e = this._dash(this._dev());
		this._src = e ? `/${e}?hapanel=${Date.now()}` : "", this._outside = !1;
	}
	_frame() {
		return this.renderRoot?.querySelector("iframe") ?? null;
	}
	_watch() {
		let e = this._frame(), t = this._dash(this._dev());
		if (!e || !t) return;
		let n = null, r = "";
		try {
			n = e.contentWindow, r = `${n?.location.pathname ?? ""}${n?.location.hash ?? ""}`;
		} catch {
			return;
		}
		if (!n || !r || r === "blank") return;
		this._kiosk(e), n !== this._hooked && (this._hooked = n, n.addEventListener("click", () => this._scheduleShot(1200), {
			capture: !0,
			passive: !0
		}));
		let i = r.startsWith(`/${t}`);
		i !== !this._outside && (this._outside = !i), i && r !== this._loc && (this._loc = r, this._sync && this._navigate(r));
	}
	_kiosk(e) {
		try {
			let t = e.contentDocument;
			if (!t) return;
			let n = we(t, "hui-root")?.shadowRoot;
			if (n && !n.getElementById("hapanel-kiosk")) {
				let e = t.createElement("style");
				e.id = "hapanel-kiosk", e.textContent = Ce, n.appendChild(e);
			}
		} catch {}
	}
	async _navigate(e) {
		let t = this._dev();
		if (!t?.online) this._err = "Display nicht verbunden.";
		else try {
			await this.hass.callWS({
				type: "hapanel/device/navigate",
				device_id: t.device_id,
				path: e
			}), this._scheduleShot(700);
		} catch (e) {
			this._err = `Display konnte nicht umschalten: ${Q(e)}`, this._scheduleShot(300);
		}
	}
	_scheduleShot(e) {
		this._shotTimer && clearTimeout(this._shotTimer), this._shotTimer = window.setTimeout(() => void this._takeShot(), e);
	}
	async _takeShot() {
		let e = this._dev();
		if (e) {
			if (this._busy) this._shotAgain = !0;
			else {
				this._busy = !0, this._err = void 0;
				try {
					let t = await this.hass.callWS({
						type: "hapanel/preview",
						device_id: e.device_id,
						source: "screen",
						scale: .5,
						quality: 80
					});
					this._shot = {
						url: `data:image/jpeg;base64,${t.image}`,
						w: t.width,
						h: t.height,
						at: Date.now()
					};
				} catch (e) {
					this._err = `Screenshot fehlgeschlagen: ${Q(e)}`;
				} finally {
					this._busy = !1, this._shotAgain && (this._shotAgain = !1, this._scheduleShot(200));
				}
			}
		}
	}
	_size(e) {
		let t = e.density || 1.5, n = Math.round(e.width / t), r = Math.round(e.height / t), i = Math.min(1, (window.innerHeight - 170) / r);
		return {
			w: n,
			h: r,
			s: Math.max(.4, Math.round(i * 1e3) / 1e3)
		};
	}
	_renderNav() {
		if (!this._views.length) return F;
		let e = this._curView(), t = this._loc.split("#")[1] ?? "";
		return N`<div class="nav">
      ${this._views.map((t) => N`<button class="${e?.idx === t.idx ? "on" : ""} ${t.subview ? "sub" : ""}" title=${t.subview ? "Unteransicht" : "Ansicht"} @click=${() => this._go(t.path)}>
          ${t.subview ? "↳ " : ""}${t.title}
        </button>`)}
    </div>
    ${e?.popups.length ? N`<div class="nav pops">
          <span class="lbl">Pop-ups:</span>
          ${e.popups.map((n) => N`<button class=${t === n ? "on" : ""} @click=${() => this._go(e.path, n)}>#${n}</button>`)}
          ${t ? N`<button @click=${() => this._go(e.path)}>schließen</button>` : F}
        </div>` : F}`;
	}
	render() {
		let e = this._dev(), t = e ? this._size(e) : void 0;
		return N`
      <div class="toolbar">
        ${this.narrow ? N`<button class="menu" title="Menü" @click=${() => this.dispatchEvent(new Event("hass-toggle-menu", {
			bubbles: !0,
			composed: !0
		}))}>☰</button>` : F}
        <h1>Wanddisplays</h1>
        <select @change=${(e) => this._select(e.target.value)}>
          ${this._devices.map((e) => N`<option value=${e.device_id} ?selected=${e.device_id === this._deviceId}>${e.online ? "●" : "○"} ${e.name.split(" · ")[0]}</option>`)}
        </select>
        ${e ? N`<span class="meta">${this._dash(e) || "kein Dashboard"} · App ${e.app_version}</span>` : F}
        <span class="tabs">
          <button class=${this._tab === "compare" ? "on" : ""} @click=${() => this._setTab("compare")}>Vergleich</button>
          <button class=${this._tab === "check" ? "on" : ""} @click=${() => this._setTab("check")}>Prüfliste</button>
        </span>
        <span class="spacer"></span>
        ${this._tab === "compare" ? N`<label><input type="checkbox" .checked=${this._sync} @change=${(e) => this._sync = e.target.checked} /> Display mitschalten</label>
              <button ?disabled=${!e || this._busy} @click=${() => this._takeShot()}>${this._busy ? "Screenshot …" : "Screenshot"}</button>` : F}
      </div>
      ${this._err ? N`<div class="msg" @click=${() => this._err = void 0}>${this._err}</div>` : F}
      ${e && this._tab === "check" ? N`<hapanel-checklist .hass=${this.hass} .deviceId=${e.device_id}></hapanel-checklist>` : e ? this._dash(e) ? N`${this._renderNav()}<div class="pair">
              <div class="col">
                <div class="cap">
                  HA-Dashboard
                  ${this._outside ? N`<button class="back" @click=${() => this._home()}>← Zurück zum Dashboard</button>` : F}
                </div>
                <div class="box" style="width:${t.w * t.s}px;height:${t.h * t.s}px">
                  <iframe src=${this._src} style="width:${t.w}px;height:${t.h}px;transform:scale(${t.s})" title="HA-Dashboard"></iframe>
                </div>
              </div>
              <div class="col">
                <div class="cap">Display ${this._shot ? N`<span class="age">${new Date(this._shot.at).toLocaleTimeString()}</span>` : F}</div>
                <div class="box shot" style="width:${t.w * t.s}px;height:${t.h * t.s}px">
                  ${this._shot ? N`<img class=${this._busy ? "busy" : ""} src=${this._shot.url} alt="Screenshot vom Display" />` : N`<div class="hint">Noch kein Screenshot.</div>`}
                </div>
              </div>
            </div>` : N`<div class="hint">Dem Display ist kein Dashboard zugewiesen (Gerät → Auswahl „Dashboard“).</div>` : N`<div class="hint">Noch kein Display angemeldet.</div>`}
    `;
	}
};
X = $, X.properties = {
	hass: { attribute: !1 },
	narrow: { type: Boolean },
	_devices: { state: !0 },
	_deviceId: { state: !0 },
	_src: { state: !0 },
	_outside: { state: !0 },
	_sync: { state: !0 },
	_shot: { state: !0 },
	_busy: { state: !0 },
	_err: { state: !0 },
	_loc: { state: !0 },
	_tab: { state: !0 },
	_views: { state: !0 }
}, X.styles = o`
    :host {
      display: block; min-height: 100vh; box-sizing: border-box; padding: 0 16px 16px;
      background: var(--primary-background-color); color: var(--primary-text-color);
      font-family: var(--ha-font-family-body, Roboto, sans-serif);
    }
    .toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; height: auto; min-height: var(--header-height, 56px); }
    h1 { font-size: 20px; font-weight: 400; margin: 0 8px 0 0; }
    .meta { opacity: 0.75; font-size: 13px; }
    .spacer { flex: 1; }
    .pair { display: flex; gap: 24px; flex-wrap: wrap; align-items: flex-start; }
    .cap { display: flex; gap: 10px; align-items: center; font-size: 13px; opacity: 0.85; margin-bottom: 6px; min-height: 30px; }
    .age { opacity: 0.7; }
    .box { position: relative; overflow: hidden; border-radius: 12px; border: 1px solid var(--divider-color, #444); background: #000; }
    iframe { border: 0; transform-origin: 0 0; display: block; background: var(--primary-background-color); }
    .shot img { display: block; width: 100%; height: 100%; object-fit: contain; object-position: top; }
    .shot img.busy { opacity: 0.6; }
    .hint { opacity: 0.7; font-size: 13px; padding: 12px; }
    .msg { padding: 8px 10px; border-radius: 8px; margin: 6px 0; background: rgba(244, 67, 54, 0.18); cursor: pointer; font-size: 13px; }
    .nav { display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0 8px; align-items: center; }
    .nav button { padding: 4px 10px; font-size: 12px; }
    .nav button.on { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    .nav button.sub { font-style: italic; }
    .nav .lbl { font-size: 12px; opacity: 0.7; }
    .tabs { display: inline-flex; gap: 4px; margin-left: 8px; }
    .tabs button.on { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button, select {
      font: inherit; font-size: 13px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 8px; padding: 6px 10px; cursor: pointer;
    }
    button:disabled { opacity: 0.45; cursor: default; }
    button.back { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    label { font-size: 13px; }
  `, customElements.get("hapanel-builder") || customElements.define("hapanel-builder", $);
export { $ as HaPanelCompare };
