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
}, g = (e, t) => !l(e, t), _ = {
	attribute: !0,
	type: String,
	converter: h,
	reflect: !1,
	useDefault: !1,
	hasChanged: g
};
Symbol.metadata ??= Symbol("metadata"), f.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var v = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = _) {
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
		return this.elementProperties.get(e) ?? _;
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
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? g)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
v.elementStyles = [], v.shadowRootOptions = { mode: "open" }, v[m("elementProperties")] = /* @__PURE__ */ new Map(), v[m("finalized")] = /* @__PURE__ */ new Map(), ie?.({ ReactiveElement: v }), (f.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/lit-html/lit-html.js
var y = globalThis, ae = (e) => e, b = y.trustedTypes, oe = b ? b.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, x = "$lit$", S = `lit$${Math.random().toFixed(9).slice(2)}$`, C = "?" + S, se = `<${C}>`, w = document, T = () => w.createComment(""), E = (e) => e === null || typeof e != "object" && typeof e != "function", D = Array.isArray, ce = (e) => D(e) || typeof e?.[Symbol.iterator] == "function", O = "[ 	\n\f\r]", k = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, le = /-->/g, ue = />/g, A = RegExp(`>|${O}(?:([^\\s"'>=/]+)(${O}*=${O}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), de = /'/g, fe = /"/g, pe = /^(?:script|style|textarea|title)$/i, j = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), M = Symbol.for("lit-noChange"), N = Symbol.for("lit-nothing"), P = /* @__PURE__ */ new WeakMap(), F = w.createTreeWalker(w, 129);
function I(e, t) {
	if (!D(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return oe === void 0 ? t : oe.createHTML(t);
}
var me = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = k;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === k ? c[1] === "!--" ? o = le : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = A) : (pe.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = A) : o = ue : o === A ? c[0] === ">" ? (o = i ?? k, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? A : c[3] === "\"" ? fe : de) : o === fe || o === de ? o = A : o === le || o === ue ? o = k : (o = A, i = void 0);
		let d = o === A && e[t + 1].startsWith("/>") ? " " : "";
		a += o === k ? n + se : l >= 0 ? (r.push(s), n.slice(0, l) + x + n.slice(l) + S + d) : n + S + (l === -2 ? t : d);
	}
	return [I(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, L = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = me(t, n);
		if (this.el = e.createElement(l, r), F.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = F.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(x)) {
					let t = u[o++], n = i.getAttribute(e).split(S), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? ge : r[1] === "?" ? _e : r[1] === "@" ? ve : B
					}), i.removeAttribute(e);
				} else e.startsWith(S) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (pe.test(i.tagName)) {
					let e = i.textContent.split(S), t = e.length - 1;
					if (t > 0) {
						i.textContent = b ? b.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], T()), F.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], T());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === C) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(S, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += S.length - 1;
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
function R(e, t, n = e, r) {
	if (t === M) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = E(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = R(e, i._$AS(e, t.values), i, r)), t;
}
var he = class {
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
		F.currentNode = r;
		let i = F.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new z(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new ye(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = F.nextNode(), a++);
		}
		return F.currentNode = w, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, z = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = N, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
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
		e = R(this, e, t), E(e) ? e === N || e == null || e === "" ? (this._$AH !== N && this._$AR(), this._$AH = N) : e !== this._$AH && e !== M && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? ce(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== N && E(this._$AH) ? this._$AA.nextSibling.data = e : this.T(w.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = L.createElement(I(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new he(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = P.get(e.strings);
		return t === void 0 && P.set(e.strings, t = new L(e)), t;
	}
	k(t) {
		D(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(T()), this.O(T()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = ae(e).nextSibling;
			ae(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, B = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = N, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = N;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = R(this, e, t, 0), a = !E(e) || e !== this._$AH && e !== M, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = R(this, r[n + o], t, o), s === M && (s = this._$AH[o]), a ||= !E(s) || s !== this._$AH[o], s === N ? e = N : e !== N && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === N ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, ge = class extends B {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === N ? void 0 : e;
	}
}, _e = class extends B {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== N);
	}
}, ve = class extends B {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = R(this, e, t, 0) ?? N) === M) return;
		let n = this._$AH, r = e === N && n !== N || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== N && (n === N || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, ye = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		R(this, e);
	}
}, be = y.litHtmlPolyfillSupport;
be?.(L, z), (y.litHtmlVersions ??= []).push("3.3.3");
var xe = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new z(t.insertBefore(T(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, V = globalThis, H = class extends v {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = xe(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return M;
	}
};
H._$litElement$ = !0, H.finalized = !0, V.litElementHydrateSupport?.({ LitElement: H });
var Se = V.litElementPolyfillSupport;
Se?.({ LitElement: H }), (V.litElementVersions ??= []).push("4.2.2");
// src/checklist.ts
var U, Ce = ["card", "badge"], W = {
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
}, G = (e) => e.key ?? `${e.where}|${e.message}`, we = (e) => [...new Map(e.map((e) => [JSON.stringify(e), e])).values()], Te = {
	tile: "Kachel",
	markdown: "Markdown",
	heading: "Überschrift",
	thermostat: "Thermostat",
	weather_forecast: "Wetter",
	"weather-forecast": "Wetter",
	button: "Button",
	entities: "Entitäten",
	entity: "Entität",
	clock: "Uhr",
	"vertical-stack": "Stapel (vertikal)",
	"horizontal-stack": "Stapel (horizontal)",
	grid: "Raster",
	conditional: "Bedingt",
	picture: "Bild",
	"custom:mushroom-template-card": "Mushroom-Vorlage",
	"custom:mushroom-chips-card": "Mushroom-Chips"
}, K = (e, t) => t.reduce((e, t) => e?.[t], e), Ee = (e) => e?.type === "custom:bubble-card" && e?.card_type === "pop-up";
function q(e, t) {
	if (!t || typeof t != "object") return;
	let n = t.condition ?? (t.entity ? "state" : void 0), r = t.entity ? e?.states?.[t.entity]?.state : void 0, i = (e) => Array.isArray(e) ? e.map(String) : e == null ? [] : [String(e)];
	switch (n) {
		case "state": return r === void 0 ? void 0 : t.state == null ? t.state_not == null ? void 0 : !i(t.state_not).includes(r) : i(t.state).includes(r);
		case "numeric_state": {
			let e = Number(r);
			return Number.isNaN(e) ? void 0 : !(t.above != null && !(e > Number(t.above)) || t.below != null && !(e < Number(t.below)));
		}
		case "user": return i(t.users).includes(e?.user?.id);
		case "and":
		case "or":
		case "not": {
			let r = (t.conditions ?? []).map((t) => q(e, t));
			return r.includes(void 0) ? void 0 : n === "and" ? r.every(Boolean) : n === "or" ? r.some(Boolean) : !r.every(Boolean);
		}
		default: return;
	}
}
function De(e, t) {
	let n = (t) => e?.states?.[t]?.attributes?.friendly_name ?? t, r = t?.condition ?? (t?.entity ? "state" : "");
	return r === "state" ? `${n(t.entity)} ${t.state == null ? "ist nicht" : "ist"} ${[t.state ?? t.state_not].flat().join(" / ")}` : r === "numeric_state" ? `${n(t.entity)}${t.above == null ? "" : ` > ${t.above}`}${t.below == null ? "" : ` < ${t.below}`}` : r === "user" ? "nur für bestimmte Benutzer" : r === "and" || r === "or" || r === "not" ? `${r}: ${(t.conditions ?? []).map((t) => De(e, t)).join("; ")}` : String(r);
}
var J = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e)), Oe = class extends H {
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
			try {
				this._cfg = await this.hass.callWS({
					type: "lovelace/config",
					url_path: this._report?.dashboard
				});
			} catch {
				this._cfg = void 0;
			}
		} catch (e) {
			this._msg = {
				kind: "error",
				text: `Prüfliste konnte nicht geladen werden: ${J(e)}`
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
				key: G(n)
			});
			t.children.forEach((e) => n(e, r));
		};
		for (let n of t.findings) n.level !== "ok" && e.push({
			view: "Dashboard",
			node: t,
			f: n,
			key: G(n)
		});
		return t.children.forEach((e) => n(e, e.label)), e;
	}
	_actions(e) {
		let t = e.f, n = [["", "– keine –"]];
		return t.target && t.replacement && n.push(["replace", "Als Kachel darstellen"]), t.target && n.push(["remove", "Entfernen"]), Ce.includes(e.node.kind) && e.node.path.length && n.push(["remove_node", e.node.kind === "badge" ? "Ganzen Badge entfernen" : "Ganze Karte entfernen"]), n.push(["ignore", "Ignorieren"]), n;
	}
	_pending() {
		return this._rows().filter((e) => this._choice[e.key]);
	}
	async _apply() {
		let e = this._report, t = this._pending();
		if (!e || !t.length) return;
		let n = t.filter((e) => [
			"replace",
			"remove",
			"remove_node"
		].includes(this._choice[e.key]));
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
					remove: we(n.flatMap((e) => this._choice[e.key] === "remove_node" ? [e.node.path] : this._choice[e.key] === "remove" && e.f.target ? [e.f.target] : [])),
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
					text: `Anwenden fehlgeschlagen: ${J(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	_openEditor(e) {
		let t = e.path, n = t[0] === "views" && typeof t[1] == "number" ? t[1] : 0;
		this.dispatchEvent(new CustomEvent("open-editor", {
			detail: {
				view: n,
				path: t
			},
			bubbles: !0,
			composed: !0
		}));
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
				text: J(e)
			};
		}
	}
	_place(e) {
		let t = this._cfg;
		if (e[0] !== "views") return "Dashboard";
		let n = K(t, e.slice(0, 2));
		for (let n = e.length; n > 2; n--) {
			let r = K(t, e.slice(0, n));
			if (Ee(r)) return `Pop-up ${r.hash ?? ""}`.trim();
		}
		switch (e[2]) {
			case void 0: return "Ansicht (Einstellungen)";
			case "badges": return "Badge";
			case "header": return "Titel";
			case "footer": return "Fußzeile";
			case "cards": return "Karten";
			case "sections": {
				let t = Number(e[3]), r = n?.sections?.[t], i = (r?.cards ?? []).find((e) => e?.type === "heading" && e.heading)?.heading ?? r?.title;
				return `Abschnitt ${t + 1}${i ? ` · ${i}` : ""}`;
			}
			default: return String(e[2]);
		}
	}
	_name(e) {
		let t = K(this._cfg, e.node.path), n = e.node.label, r = n.split(" · ")[0];
		if (!t || typeof t != "object") return {
			name: n.split(" · ")[1] ?? r,
			kind: r
		};
		let i;
		i = e.node.kind === "badge" ? t.type && t.type !== "entity" ? `${t.type[0].toUpperCase()}${t.type.slice(1)}-Badge` : "Entität-Badge" : e.node.kind === "view" ? "Ansicht" : t.type === "custom:bubble-card" ? `Bubble-${t.card_type === "pop-up" ? "Pop-up" : (t.card_type ?? "button").replace(/^./, (e) => e.toUpperCase())}` : Te[t.type] ?? String(t.type ?? r);
		let a = (e) => typeof e == "string" ? this.hass?.states?.[e]?.attributes?.friendly_name ?? e : void 0, o = (e) => typeof e == "string" && e.trim() && !/{{|{%/.test(e) ? e.trim() : void 0, s = [
			t.tap_action,
			t.badge_action,
			t.button_action?.tap_action
		].find((e) => e?.navigation_path)?.navigation_path;
		return {
			name: o(t.name) ?? o(t.heading) ?? o(t.primary) ?? o(t.title) ?? a(t.entity) ?? (Ee(t) ? t.hash : void 0) ?? o(t.text) ?? (o(t.content) ? t.content.replace(/[#*_>`]/g, "").trim().split("\n")[0].slice(0, 40) : void 0) ?? (typeof t.content == "string" ? `${i} (Vorlage)` : void 0) ?? (s ? `→ ${s}` : void 0) ?? i,
			kind: i
		};
	}
	_hidden(e) {
		let t = this._cfg;
		if (t) for (let n = e.length; n >= 2; n--) {
			let r = K(t, e.slice(0, n));
			if (!r || typeof r != "object" || Array.isArray(r)) continue;
			let i = [...Array.isArray(r.visibility) ? r.visibility : [], ...r.type === "conditional" && Array.isArray(r.conditions) ? r.conditions : []];
			for (let e of i) if (q(this.hass, e) === !1) return `Aktuell ausgeblendet – sichtbar, wenn ${De(this.hass, e)}`;
		}
	}
	_row(e, t) {
		let n = W[e.f.level], { name: r, kind: i } = this._name(e), a = this._hidden(e.node.path);
		return j`<div class="row ${n.cls} ${t ? "ignored" : ""}">
      <span class="chip ${n.cls}">${n.text}</span>
      <div class="txt">
        <div class="lbl">
          <span class="place">${this._place(e.node.path)}</span>
          <span class="name">${r}</span>
          ${i === r ? N : j`<span class="kind">${i}</span>`}
          ${a ? j`<span class="hidtxt" title=${a}><ha-icon class="hid" icon="mdi:eye-off-outline"></ha-icon> ausgeblendet</span>` : N}
        </div>
        <div class="message">${e.f.message}</div>
        ${e.f.hint ? j`<div class="hint2">Tipp: ${e.f.hint}</div>` : N}
      </div>
      <button class="small" title="Im Viewer im HA-Editor öffnen" @click=${() => this._openEditor(e.node)}>✎ Bearbeiten</button>
      ${t ? j`<button class="small" @click=${() => this._unignore([e.key])}>Wieder anzeigen</button>` : j`<select
            .value=${this._choice[e.key] ?? ""}
            @change=${(t) => this._choice = {
			...this._choice,
			[e.key]: t.target.value
		}}
          >
            ${this._actions(e).map(([t, n]) => j`<option value=${t} ?selected=${(this._choice[e.key] ?? "") === t}>${n}</option>`)}
          </select>`}
    </div>`;
	}
	render() {
		let e = this._report;
		if (!e) return j`<div class="hint">Lädt …</div>`;
		if (e.error) return j`<div class="msg error">${e.error}</div>`;
		let t = new Set(e.ignored), n = this._rows().sort((e, t) => W[e.f.level].order - W[t.f.level].order), r = n.filter((e) => !t.has(e.key) && (this._showInfo || e.f.level !== "superfluous")), i = n.filter((e) => t.has(e.key)), a = (e) => n.filter((n) => !t.has(n.key) && n.f.level === e).length, o = [...new Set(r.map((e) => e.view))], s = this._pending().length;
		return j`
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
      ${this._msg ? j`<div class="msg ${this._msg.kind}" @click=${() => this._msg = void 0}>${this._msg.text}</div>` : N}
      ${r.length ? o.map((e) => j`<section class="group">
              <h3><span>${e}</span></h3>
              ${r.filter((t) => t.view === e).map((e) => this._row(e, !1))}
            </section>`) : j`<div class="msg ok">Keine offenen Befunde.</div>`}
      ${i.length ? j`<section class="group">
            <h3 class="toggle" @click=${() => this._showIgnored = !this._showIgnored}>${this._showIgnored ? "▾" : "▸"} Ignoriert (${i.length})</h3>
            ${this._showIgnored ? j`${i.map((e) => this._row(e, !0))}
                  <button class="small" @click=${() => this._unignore(i.map((e) => e.key))}>Alle wieder anzeigen</button>` : N}
          </section>` : N}
    `;
	}
};
U = Oe, U.properties = {
	hass: { attribute: !1 },
	deviceId: { type: String },
	_report: { state: !0 },
	_choice: { state: !0 },
	_busy: { state: !0 },
	_msg: { state: !0 },
	_showInfo: { state: !0 },
	_showIgnored: { state: !0 },
	_cfg: { state: !0 }
}, U.styles = o`
    :host { display: block; max-width: 1000px; }
    .head { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; position: sticky; top: 0; z-index: 1;
      background: var(--primary-background-color); padding: 6px 0; }
    .meta { opacity: 0.7; font-size: 12px; }
    .spacer { flex: 1; }
    .group { margin: 12px 0; }
    h3 { font-size: 14px; font-weight: 600; margin: 0 0 6px; display: flex; align-items: center; gap: 10px; }
    h3 > span { opacity: 0.85; }
    h3.toggle { cursor: pointer; }
    .row { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 10px; margin-bottom: 6px;
      background: var(--card-background-color, #1c1c1c); border: 1px solid var(--divider-color, #333); }
    .row.ignored { opacity: 0.55; }
    .txt { flex: 1; min-width: 0; }
    .lbl { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .message { font-size: 12px; opacity: 0.9; margin-top: 2px; }
    .hint2 { font-size: 12px; opacity: 0.65; margin-top: 2px; }
    .lbl { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; white-space: normal; }
    .place { font-weight: 400; opacity: 0.7; }
    .place::after { content: "›"; margin-left: 6px; }
    .kind { font-size: 11px; font-weight: 400; opacity: 0.6; border: 1px solid var(--divider-color, #444); border-radius: 6px; padding: 0 5px; }
    .hid { --mdc-icon-size: 16px; opacity: 0.7; }
    .hidtxt { font-size: 11px; font-weight: 400; opacity: 0.65; cursor: help; display: inline-flex; align-items: center; gap: 2px; }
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
  `, customElements.get("hapanel-checklist") || customElements.define("hapanel-checklist", Oe);
// src/hapanel-builder.ts
var Y;
function X(e, t) {
	for (let n of e ?? []) n && typeof n == "object" && (n.type === "custom:bubble-card" && n.card_type === "pop-up" && typeof n.hash == "string" && t.push(n.hash.replace(/^#/, "")), Array.isArray(n.cards) && X(n.cards, t), n.card && typeof n.card == "object" && X([n.card], t));
}
var ke = "\n  .header, .toolbar { display: none !important; }\n  #view, hui-view-container { padding-top: 0 !important; margin-top: 0 !important; }\n  :host { --header-height: 0px !important; }\n", Z = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e));
function Q(e, t, n = 0) {
	if (n > 30 || !e) return;
	let r = [];
	e.shadowRoot && r.push(e.shadowRoot), r.push(...Array.from(e.children ?? []));
	for (let e of r) {
		if (e.localName === t) return e;
		let r = Q(e, t, n + 1);
		if (r) return r;
	}
}
var $ = class extends H {
	constructor() {
		super(), this._started = !1, this._shotAgain = !1, this._devices = [], this._deviceId = "", this._src = "", this._outside = !1, this._sync = !0, this._busy = !1, this._loc = "", this._views = [], this._side = "check";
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
			let t = new URLSearchParams(location.search).get("device") ?? "", n = this._devices.find((e) => e.device_id === t) ?? this._devices.find((t) => t.device_id === e) ?? this._devices.find((e) => e.online) ?? this._devices[0];
			n && this._select(n.device_id);
		} catch (e) {
			this._err = `Displays konnten nicht geladen werden: ${Z(e)}`;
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
	_showShot() {
		this._side = "shot", this._scheduleShot(0);
	}
	_openEditor(e, t) {
		let n = this._dash(this._dev());
		n && (this._loc = "", this._hooked = void 0, this._loadViews(), this._src = `/${n}/${e}?edit=1&hapanel=${Date.now()}`, this._editReq = t ? {
			path: t,
			tries: 0,
			fired: 0
		} : void 0);
	}
	_openCardEditor(e, t) {
		let n = this._editReq;
		if (!n) return;
		if (++n.tries > 60) {
			this._editReq = void 0, this._err = "Editor konnte nicht geöffnet werden – Element bitte im Bearbeitungsmodus anklicken.";
			return;
		}
		let r = Q(e, "hui-root");
		if (!r?.lovelace) return;
		if (!r.lovelace.editMode) {
			r.lovelace.setEditMode?.(!0);
			return;
		}
		if (Q(e, "hui-dialog-edit-card") || Q(e, "hui-dialog-edit-badge")) {
			this._editReq = void 0;
			return;
		}
		let i = [], a = (e, t = 0) => {
			if (!(!e || t > 40)) {
				(e.localName === "hui-card-edit-mode" || e.localName === "hui-badge-edit-mode") && i.push(e), e.shadowRoot && a(e.shadowRoot, t + 1);
				for (let n of Array.from(e.children ?? [])) a(n, t + 1);
			}
		};
		a(r);
		let o;
		for (let e of i) {
			let t = Array.isArray(e.path) ? e.path : [];
			t.length && t.length <= n.path.length && t.every((e, t) => e === n.path[t]) && (!o || t.length > o.path.length) && (o = e);
		}
		if (!o) {
			i.length && n.tries > 6 && (this._editReq = void 0);
			return;
		}
		if (n.fired && n.tries % 3) return;
		n.fired++, o.scrollIntoView?.({ block: "center" });
		let s = o.localName === "hui-badge-edit-mode" ? "ll-edit-badge" : "ll-edit-card";
		o.dispatchEvent(new t.CustomEvent(s, {
			detail: { path: o.path },
			bubbles: !0,
			composed: !0
		}));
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
				X(e.cards ?? [], n);
				for (let t of e.sections ?? []) X(t.cards ?? [], n);
				return e.header?.card && X([e.header.card], n), {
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
		this._kiosk(e);
		try {
			this._openCardEditor(e.contentDocument, n);
		} catch {}
		n !== this._hooked && (this._hooked = n, n.addEventListener("click", () => this._scheduleShot(1200), {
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
			let n = Q(t, "hui-root"), r = n?.shadowRoot;
			if (!r) return;
			let i = r.getElementById("hapanel-kiosk");
			i || (i = t.createElement("style"), i.id = "hapanel-kiosk", r.appendChild(i));
			let a = n.lovelace?.editMode ? "" : ke;
			i.textContent !== a && (i.textContent = a);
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
			this._err = `Display konnte nicht umschalten: ${Z(e)}`, this._scheduleShot(300);
		}
	}
	_scheduleShot(e) {
		this._side === "shot" && (this._shotTimer && clearTimeout(this._shotTimer), this._shotTimer = window.setTimeout(() => void this._takeShot(), e));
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
					this._err = `Screenshot fehlgeschlagen: ${Z(e)}`;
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
		if (!this._views.length) return N;
		let e = this._curView(), t = this._loc.split("#")[1] ?? "";
		return j`<div class="nav">
      ${this._views.map((t) => j`<button class="${e?.idx === t.idx ? "on" : ""} ${t.subview ? "sub" : ""}" title=${t.subview ? "Unteransicht" : "Ansicht"} @click=${() => this._go(t.path)}>
          ${t.subview ? "↳ " : ""}${t.title}
        </button>`)}
    </div>
    ${e?.popups.length ? j`<div class="nav pops">
          <span class="lbl">Pop-ups:</span>
          ${e.popups.map((n) => j`<button class=${t === n ? "on" : ""} @click=${() => this._go(e.path, n)}>#${n}</button>`)}
          ${t ? j`<button @click=${() => this._go(e.path)}>schließen</button>` : N}
        </div>` : N}`;
	}
	render() {
		let e = this._dev(), t = e ? this._size(e) : void 0;
		return j`
      <div class="toolbar">
        ${this.narrow ? j`<button class="menu" title="Menü" @click=${() => this.dispatchEvent(new Event("hass-toggle-menu", {
			bubbles: !0,
			composed: !0
		}))}>☰</button>` : N}
        <h1>Wanddisplays</h1>
        <select @change=${(e) => this._select(e.target.value)}>
          ${this._devices.map((e) => j`<option value=${e.device_id} ?selected=${e.device_id === this._deviceId}>${e.online ? "●" : "○"} ${e.name.split(" · ")[0]}</option>`)}
        </select>
        ${e ? j`<span class="meta">${this._dash(e) || "kein Dashboard"} · App ${e.app_version}</span>` : N}
        <span class="spacer"></span>
        ${e ? j`<label><input type="checkbox" .checked=${this._sync} @change=${(e) => this._sync = e.target.checked} /> Display mitschalten</label>
              ${this._side === "shot" ? j`<button ?disabled=${!e || this._busy} @click=${() => this._takeShot()}>${this._busy ? "Screenshot …" : "Screenshot"}</button>` : N}` : N}
      </div>
      ${this._err ? j`<div class="msg" @click=${() => this._err = void 0}>${this._err}</div>` : N}
      ${e ? this._dash(e) ? j`${this._renderNav()}<div class="pair">
              <div class="col">
                <div class="cap">
                  HA-Dashboard
                  ${this._outside ? j`<button class="back" @click=${() => this._home()}>← Zurück zum Dashboard</button>` : N}
                </div>
                <div class="box" style="width:${t.w * t.s}px;height:${t.h * t.s}px">
                  <iframe src=${this._src} style="width:${t.w}px;height:${t.h}px;transform:scale(${t.s})" title="HA-Dashboard"></iframe>
                </div>
              </div>
              <div class="col side">
                <div class="cap">
                  <span class="tabs">
                    <button class=${this._side === "check" ? "on" : ""} @click=${() => this._side = "check"}>Prüfliste</button>
                    <button class=${this._side === "shot" ? "on" : ""} @click=${() => this._showShot()}>Echtbild</button>
                  </span>
                  ${this._side === "shot" && this._shot ? j`<span class="age">${new Date(this._shot.at).toLocaleTimeString()}</span>` : N}
                </div>
                ${this._side === "check" ? j`<div class="list" style="height:${t.h * t.s}px">
                      <hapanel-checklist
                        .hass=${this.hass}
                        .deviceId=${e.device_id}
                        @open-editor=${(e) => this._openEditor(e.detail.view, e.detail.path)}
                      ></hapanel-checklist>
                    </div>` : j`<div class="box shot" style="width:${t.w * t.s}px;height:${t.h * t.s}px">
                      ${this._shot ? j`<img class=${this._busy ? "busy" : ""} src=${this._shot.url} alt="Screenshot vom Display" />` : j`<div class="hint">Noch kein Screenshot.</div>`}
                    </div>`}
              </div>
            </div>` : j`<div class="hint">Dem Display ist kein Dashboard zugewiesen (Gerät → Auswahl „Dashboard“).</div>` : j`<div class="hint">Noch kein Display angemeldet.</div>`}
    `;
	}
};
Y = $, Y.properties = {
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
	_views: { state: !0 },
	_side: { state: !0 }
}, Y.styles = o`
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
    .side { flex: 1; min-width: 340px; }
    .side .tabs { margin-left: 0; }
    .list { overflow: auto; border-radius: 12px; border: 1px solid var(--divider-color, #444); padding: 0 12px; box-sizing: border-box; }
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
