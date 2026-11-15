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
var y = globalThis, b = (e) => e, x = y.trustedTypes, S = x ? x.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, C = "$lit$", w = `lit$${Math.random().toFixed(9).slice(2)}$`, T = "?" + w, ae = `<${T}>`, E = document, D = () => E.createComment(""), O = (e) => e === null || typeof e != "object" && typeof e != "function", k = Array.isArray, oe = (e) => k(e) || typeof e?.[Symbol.iterator] == "function", A = "[ 	\n\f\r]", j = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, M = /-->/g, N = />/g, P = RegExp(`>|${A}(?:([^\\s"'>=/]+)(${A}*=${A}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), F = /'/g, I = /"/g, L = /^(?:script|style|textarea|title)$/i, R = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), z = Symbol.for("lit-noChange"), B = Symbol.for("lit-nothing"), V = /* @__PURE__ */ new WeakMap(), H = E.createTreeWalker(E, 129);
function U(e, t) {
	if (!k(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return S === void 0 ? t : S.createHTML(t);
}
var se = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = j;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === j ? c[1] === "!--" ? o = M : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = P) : (L.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = P) : o = N : o === P ? c[0] === ">" ? (o = i ?? j, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? P : c[3] === "\"" ? I : F) : o === I || o === F ? o = P : o === M || o === N ? o = j : (o = P, i = void 0);
		let d = o === P && e[t + 1].startsWith("/>") ? " " : "";
		a += o === j ? n + ae : l >= 0 ? (r.push(s), n.slice(0, l) + C + n.slice(l) + w + d) : n + w + (l === -2 ? t : d);
	}
	return [U(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, W = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = se(t, n);
		if (this.el = e.createElement(l, r), H.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = H.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(C)) {
					let t = u[o++], n = i.getAttribute(e).split(w), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? le : r[1] === "?" ? ue : r[1] === "@" ? de : q
					}), i.removeAttribute(e);
				} else e.startsWith(w) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (L.test(i.tagName)) {
					let e = i.textContent.split(w), t = e.length - 1;
					if (t > 0) {
						i.textContent = x ? x.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], D()), H.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], D());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === T) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(w, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += w.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = E.createElement("template");
		return n.innerHTML = e, n;
	}
};
function G(e, t, n = e, r) {
	if (t === z) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = O(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = G(e, i._$AS(e, t.values), i, r)), t;
}
var ce = class {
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
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? E).importNode(t, !0);
		H.currentNode = r;
		let i = H.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new K(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new fe(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = H.nextNode(), a++);
		}
		return H.currentNode = E, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, K = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = B, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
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
		e = G(this, e, t), O(e) ? e === B || e == null || e === "" ? (this._$AH !== B && this._$AR(), this._$AH = B) : e !== this._$AH && e !== z && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? oe(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== B && O(this._$AH) ? this._$AA.nextSibling.data = e : this.T(E.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = W.createElement(U(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new ce(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = V.get(e.strings);
		return t === void 0 && V.set(e.strings, t = new W(e)), t;
	}
	k(t) {
		k(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(D()), this.O(D()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = b(e).nextSibling;
			b(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, q = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = B, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = B;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = G(this, e, t, 0), a = !O(e) || e !== this._$AH && e !== z, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = G(this, r[n + o], t, o), s === z && (s = this._$AH[o]), a ||= !O(s) || s !== this._$AH[o], s === B ? e = B : e !== B && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === B ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, le = class extends q {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === B ? void 0 : e;
	}
}, ue = class extends q {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== B);
	}
}, de = class extends q {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = G(this, e, t, 0) ?? B) === z) return;
		let n = this._$AH, r = e === B && n !== B || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== B && (n === B || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, fe = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		G(this, e);
	}
}, pe = y.litHtmlPolyfillSupport;
pe?.(W, K), (y.litHtmlVersions ??= []).push("3.3.3");
var me = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new K(t.insertBefore(D(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, J = globalThis, Y = class extends v {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = me(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return z;
	}
};
Y._$litElement$ = !0, Y.finalized = !0, J.litElementHydrateSupport?.({ LitElement: Y });
var he = J.litElementPolyfillSupport;
he?.({ LitElement: Y }), (J.litElementVersions ??= []).push("4.2.2");
// src/hapanel-builder.ts
var X, Z = {
	ok: "geht",
	superfluous: "überflüssig",
	partial: "teilweise",
	unsupported: "geht nicht"
}, Q = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e));
function $(e, t, n) {
	if (Array.isArray(e)) return e.map((e) => $(e, t, n));
	if (e && typeof e == "object") {
		let r = {};
		for (let [i, a] of Object.entries(e)) r[i] = i === "navigation_path" && typeof a == "string" && (a === `/${t}` || a.startsWith(`/${t}/`)) ? `/${n}` + a.slice(t.length + 1) : $(a, t, n);
		return r;
	}
	return e;
}
var ge = class extends Y {
	constructor() {
		super(), this._config = null, this._loaded = !1, this._dashboards = [], this._selected = "", this._snapshot = "", this._choice = {}, this._busy = !1, this._onlyIssues = !0, this._backups = [], this._newTitle = "", this._newPath = "";
	}
	updated() {
		this.hass && !this._loaded && (this._loaded = !0, this._loadDashboards());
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
				text: `Dashboards konnten nicht geladen werden: ${Q(e)}`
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
	async _analyze() {
		if (this._selected) {
			this._busy = !0, this._message = void 0;
			try {
				this._remember(this._selected), this._config = await this._fetchConfig(), this._snapshot = JSON.stringify(this._config), this._analysis = await this.hass.callWS({
					type: "hapanel/analyze",
					url_path: this._selected,
					config: this._config
				});
				let e = {};
				this._walkFindings(this._analysis.tree, (t) => {
					t.target && (e[t.where] = t.default);
				}), this._choice = e, await this._loadBackups();
			} catch (e) {
				this._analysis = void 0, this._message = {
					kind: "error",
					text: `Prüfung fehlgeschlagen: ${Q(e)}`
				};
			} finally {
				this._busy = !1;
			}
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
			t.target && this._choice[t.where] && e.push(t.target);
		}), e;
	}
	async _cleaned() {
		return (await this.hass.callWS({
			type: "hapanel/apply",
			config: this._config,
			targets: this._targets()
		})).config;
	}
	async _applyInPlace() {
		let e = this._targets().length;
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
					text: `Speichern fehlgeschlagen: ${Q(e)}`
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
				let n = $(await this._cleaned(), this._selected, e);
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
					text: `Anlegen fehlgeschlagen: ${Q(e)}`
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
					text: `Wiederherstellen fehlgeschlagen: ${Q(e)}`
				};
			} finally {
				this._busy = !1;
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
	_setAll(e, t) {
		if (!this._analysis) return;
		let n = { ...this._choice };
		this._walkFindings(this._analysis.tree, (r) => {
			r.target && (e === "all" || r.level === e) && (n[r.where] = t);
		}), this._choice = n;
	}
	_finding(e) {
		return R`<li class="finding">
      <label>${e.target ? R`<input
          type="checkbox"
          .checked=${!!this._choice[e.where]}
          @change=${(t) => {
			this._choice = {
				...this._choice,
				[e.where]: t.target.checked
			};
		}}
          title="Entfernen"
        />` : R`<span class="nobox"></span>`}<span class="dot ${e.level}"></span><span>${e.message}</span></label>
      ${e.target ? R`<code>${e.where}</code>` : B}
    </li>`;
	}
	_node(e, t = 0) {
		if (this._onlyIssues && e.level === "ok" && t > 0) return B;
		let n = e.children.map((e) => this._node(e, t + 1)), r = R`
      ${e.findings.length ? R`<ul>${e.findings.map((e) => this._finding(e))}</ul>` : B}
      ${n}
    `;
		if (t === 0) return r;
		let i = e.kind === "view" || e.level === "unsupported" || e.level === "partial";
		return R`<details class="node ${e.kind}" ?open=${i}>
      <summary>
        <span class="tag ${e.level}">${Z[e.level]}</span>
        <span class="label">${e.label}</span>
      </summary>
      <div class="inner">${r}</div>
    </details>`;
	}
	render() {
		let e = this._analysis, t = this._targets().length;
		return R`
      <div class="toolbar">
        ${this.narrow ? R`<button class="icon" @click=${this._toggleMenu} title="Menü">☰</button>` : B}
        <h1>Panel-Builder</h1>
        ${e ? R`<span class="ver">geprüft gegen HA Panel ${e.app_version}</span>` : B}
      </div>
      <div class="content">
        <section class="card">
          <h2>Dashboard</h2>
          <div class="row">
            <select
              .value=${this._selected}
              @change=${(e) => {
			this._selected = e.target.value, this._analysis = void 0;
		}}
            >
              <option value="" ?selected=${!this._selected}>– auswählen –</option>
              ${this._dashboards.map((e) => R`<option value=${e.url_path} ?selected=${e.url_path === this._selected}>
                  ${e.title} (${e.url_path})
                </option>`)}
            </select>
            <button class="primary" ?disabled=${!this._selected || this._busy} @click=${this._analyze}>
              ${e ? "Neu prüfen" : "Prüfen"}
            </button>
          </div>
          <p class="hint">
            Zeigt je Karte und Option, was HA Panel darstellen kann. Markierte Punkte werden beim Anwenden entfernt.
          </p>
        </section>

        ${this._message ? R`<div class="msg ${this._message.kind}">${this._message.text}</div>` : B}

        ${e ? R`
              <section class="card">
                <h2>Ergebnis</h2>
                <div class="chips">
                  <span class="chip">${e.summary.cards} Karten</span>
                  ${[
			"ok",
			"partial",
			"superfluous",
			"unsupported"
		].map((t) => R`<span class="chip"><span class="dot ${t}"></span>${e.summary.cards_by_level[t]} ${Z[t]}</span>`)}
                  <span class="chip">${e.summary.findings} Hinweise</span>
                </div>
                <div class="row wrap">
                  <label class="switch">
                    <input
                      type="checkbox"
                      .checked=${this._onlyIssues}
                      @change=${(e) => this._onlyIssues = e.target.checked}
                    />
                    Nur Abweichungen zeigen
                  </label>
                  <button @click=${() => this._setAll("all", !0)}>Alle markieren</button>
                  <button @click=${() => this._setAll("all", !1)}>Keine</button>
                  <button @click=${() => this._setAll("superfluous", !0)}>Überflüssiges markieren</button>
                </div>
                <div class="tree">${this._node(e.tree)}</div>
              </section>

              <section class="card">
                <h2>Anwenden</h2>
                <p class="hint">${t} Änderung(en) ausgewählt.</p>
                <div class="row wrap">
                  <button class="primary" ?disabled=${!t || this._busy} @click=${this._applyInPlace}>
                    In diesem Dashboard speichern
                  </button>
                </div>
                <h3>Oder als neues Dashboard</h3>
                <div class="row wrap">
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
                  <button ?disabled=${!this._newPath || this._busy} @click=${this._saveAsNew}>Anlegen</button>
                </div>
              </section>

              <section class="card">
                <h2>Sicherungen</h2>
                ${this._backups.length ? R`<ul class="backups">
                      ${this._backups.map((e) => R`<li>
                          <span>${this._date(e.created)} · ${e.reason}</span>
                          <button ?disabled=${this._busy} @click=${() => this._restore(e)}>Wiederherstellen</button>
                        </li>`)}
                    </ul>` : R`<p class="hint">Noch keine Sicherung für dieses Dashboard.</p>`}
              </section>
            ` : B}
      </div>
    `;
	}
};
X = ge, X.properties = {
	hass: { attribute: !1 },
	narrow: { type: Boolean },
	panel: { attribute: !1 },
	_dashboards: { state: !0 },
	_selected: { state: !0 },
	_analysis: { state: !0 },
	_choice: { state: !0 },
	_busy: { state: !0 },
	_message: { state: !0 },
	_onlyIssues: { state: !0 },
	_backups: { state: !0 },
	_newTitle: { state: !0 },
	_newPath: { state: !0 }
}, X.styles = o`
    :host {
      display: block;
      min-height: 100vh;
      background: var(--primary-background-color);
      color: var(--primary-text-color);
      font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif);
    }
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
    .content { max-width: 1000px; margin: 0 auto; padding: 16px; display: flex; flex-direction: column; gap: 16px; }
    .card {
      background: var(--card-background-color);
      border-radius: var(--ha-card-border-radius, 12px);
      border: 1px solid var(--divider-color);
      padding: 16px;
    }
    h2 { margin: 0 0 12px; font-size: 18px; font-weight: 500; }
    h3 { margin: 16px 0 8px; font-size: 15px; font-weight: 500; }
    .row { display: flex; gap: 8px; align-items: center; }
    .row.wrap { flex-wrap: wrap; margin: 8px 0; }
    select, input:not([type]), input[type="text"] {
      flex: 1;
      min-width: 160px;
      padding: 8px;
      border-radius: 6px;
      border: 1px solid var(--divider-color);
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
      font-size: 14px;
    }
    button {
      padding: 8px 14px;
      border-radius: 6px;
      border: 1px solid var(--divider-color);
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
      cursor: pointer;
      font-size: 14px;
    }
    button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
    button:disabled { opacity: 0.5; cursor: default; }
    button.icon { background: none; border: none; color: inherit; font-size: 20px; padding: 4px 8px; }
    .hint { color: var(--secondary-text-color); font-size: 13px; margin: 8px 0 0; }
    .msg { padding: 10px 14px; border-radius: 8px; }
    .msg.ok { background: rgba(76, 175, 80, 0.15); }
    .msg.error { background: rgba(244, 67, 54, 0.15); }
    .msg.info { background: rgba(33, 150, 243, 0.15); }
    .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
    .chip {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 4px 10px; border-radius: 12px; font-size: 13px;
      background: var(--secondary-background-color);
    }
    .dot { width: 10px; height: 10px; border-radius: 50%; flex: none; display: inline-block; }
    .dot.ok, .tag.ok { background: var(--success-color, #4caf50); }
    .dot.partial, .tag.partial { background: var(--warning-color, #ff9800); }
    .dot.superfluous, .tag.superfluous { background: var(--disabled-color, #9e9e9e); }
    .dot.unsupported, .tag.unsupported { background: var(--error-color, #f44336); }
    .tag { color: #fff; font-size: 11px; padding: 2px 8px; border-radius: 10px; white-space: nowrap; }
    .switch { display: inline-flex; align-items: center; gap: 6px; font-size: 14px; margin-right: 8px; }
    details.node { border-left: 2px solid var(--divider-color); margin: 4px 0 4px 4px; padding-left: 8px; }
    details.view { border-left-color: var(--primary-color); }
    summary { cursor: pointer; display: flex; align-items: center; gap: 8px; padding: 4px 0; list-style: none; }
    summary::-webkit-details-marker { display: none; }
    summary::before { content: "▸"; color: var(--secondary-text-color); }
    details[open] > summary::before { content: "▾"; }
    .label { font-size: 14px; overflow-wrap: anywhere; }
    .inner { padding-left: 4px; }
    ul { list-style: none; margin: 4px 0; padding: 0; }
    li.finding { padding: 3px 0; font-size: 13px; }
    li.finding label { display: flex; gap: 8px; align-items: flex-start; }
    li.finding .dot { margin-top: 4px; }
    li.finding code { display: block; margin-left: 46px; color: var(--secondary-text-color); font-size: 11px; overflow-wrap: anywhere; }
    .nobox { width: 13px; flex: none; }
    .backups li { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 4px 0; }
  `, customElements.get("hapanel-builder") || customElements.define("hapanel-builder", ge);
