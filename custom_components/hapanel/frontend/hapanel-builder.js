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
})(e) : e, { is: l, defineProperty: u, getOwnPropertyDescriptor: d, getOwnPropertyNames: f, getOwnPropertySymbols: p, getPrototypeOf: m } = Object, h = globalThis, g = h.trustedTypes, ee = g ? g.emptyScript : "", te = h.reactiveElementPolyfillSupport, _ = (e, t) => e, v = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? ee : null;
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
}, ne = (e, t) => !l(e, t), re = {
	attribute: !0,
	type: String,
	converter: v,
	reflect: !1,
	useDefault: !1,
	hasChanged: ne
};
Symbol.metadata ??= Symbol("metadata"), h.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var y = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = re) {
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
		return this.elementProperties.get(e) ?? re;
	}
	static _$Ei() {
		if (this.hasOwnProperty(_("elementProperties"))) return;
		let e = m(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(_("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(_("properties"))) {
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
			let i = (n.converter?.toAttribute === void 0 ? v : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? v : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? ne)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
y.elementStyles = [], y.shadowRootOptions = { mode: "open" }, y[_("elementProperties")] = /* @__PURE__ */ new Map(), y[_("finalized")] = /* @__PURE__ */ new Map(), te?.({ ReactiveElement: y }), (h.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/lit-html/lit-html.js
var b = globalThis, ie = (e) => e, x = b.trustedTypes, ae = x ? x.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, oe = "$lit$", S = `lit$${Math.random().toFixed(9).slice(2)}$`, C = "?" + S, se = `<${C}>`, w = document, T = () => w.createComment(""), E = (e) => e === null || typeof e != "object" && typeof e != "function", D = Array.isArray, ce = (e) => D(e) || typeof e?.[Symbol.iterator] == "function", O = "[ 	\n\f\r]", k = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, le = /-->/g, ue = />/g, A = RegExp(`>|${O}(?:([^\\s"'>=/]+)(${O}*=${O}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), j = /'/g, de = /"/g, fe = /^(?:script|style|textarea|title)$/i, M = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), N = Symbol.for("lit-noChange"), P = Symbol.for("lit-nothing"), pe = /* @__PURE__ */ new WeakMap(), F = w.createTreeWalker(w, 129);
function me(e, t) {
	if (!D(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return ae === void 0 ? t : ae.createHTML(t);
}
var he = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = k;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === k ? c[1] === "!--" ? o = le : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = A) : (fe.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = A) : o = ue : o === A ? c[0] === ">" ? (o = i ?? k, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? A : c[3] === "\"" ? de : j) : o === de || o === j ? o = A : o === le || o === ue ? o = k : (o = A, i = void 0);
		let d = o === A && e[t + 1].startsWith("/>") ? " " : "";
		a += o === k ? n + se : l >= 0 ? (r.push(s), n.slice(0, l) + oe + n.slice(l) + S + d) : n + S + (l === -2 ? t : d);
	}
	return [me(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, I = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = he(t, n);
		if (this.el = e.createElement(l, r), F.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = F.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(oe)) {
					let t = u[o++], n = i.getAttribute(e).split(S), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? _e : r[1] === "?" ? ve : r[1] === "@" ? ye : z
					}), i.removeAttribute(e);
				} else e.startsWith(S) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (fe.test(i.tagName)) {
					let e = i.textContent.split(S), t = e.length - 1;
					if (t > 0) {
						i.textContent = x ? x.emptyScript : "";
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
function L(e, t, n = e, r) {
	if (t === N) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = E(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = L(e, i._$AS(e, t.values), i, r)), t;
}
var ge = class {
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
				s.type === 2 ? t = new R(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new be(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = F.nextNode(), a++);
		}
		return F.currentNode = w, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, R = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = P, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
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
		e = L(this, e, t), E(e) ? e === P || e == null || e === "" ? (this._$AH !== P && this._$AR(), this._$AH = P) : e !== this._$AH && e !== N && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? ce(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== P && E(this._$AH) ? this._$AA.nextSibling.data = e : this.T(w.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = I.createElement(me(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new ge(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = pe.get(e.strings);
		return t === void 0 && pe.set(e.strings, t = new I(e)), t;
	}
	k(t) {
		D(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(T()), this.O(T()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = ie(e).nextSibling;
			ie(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, z = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = P, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = P;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = L(this, e, t, 0), a = !E(e) || e !== this._$AH && e !== N, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = L(this, r[n + o], t, o), s === N && (s = this._$AH[o]), a ||= !E(s) || s !== this._$AH[o], s === P ? e = P : e !== P && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === P ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, _e = class extends z {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === P ? void 0 : e;
	}
}, ve = class extends z {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== P);
	}
}, ye = class extends z {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = L(this, e, t, 0) ?? P) === N) return;
		let n = this._$AH, r = e === P && n !== P || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== P && (n === P || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, be = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		L(this, e);
	}
}, xe = b.litHtmlPolyfillSupport;
xe?.(I, R), (b.litHtmlVersions ??= []).push("3.3.3");
var Se = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new R(t.insertBefore(T(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, B = globalThis, V = class extends y {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = Se(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return N;
	}
};
V._$litElement$ = !0, V.finalized = !0, B.litElementHydrateSupport?.({ LitElement: V });
var Ce = B.litElementPolyfillSupport;
Ce?.({ LitElement: V }), (B.litElementVersions ??= []).push("4.2.2");
// src/overlay.ts
var we = {
	ok: "#4caf50",
	partial: "#ff9800",
	superfluous: "#9e9e9e",
	unsupported: "#f44336"
};
function H(e, t, n = [], r = 0) {
	if (r > 40) return n;
	let i = e instanceof Element && e.shadowRoot ? [e.shadowRoot, ...Array.from(e.children)] : Array.from(e.children ?? []);
	for (let e of i) e instanceof Element && e.localName === t ? n.push(e) : H(e, t, n, r + 1);
	return n;
}
function U(e, t) {
	return H(e, t)[0];
}
function Te(e) {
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
var Ee = class {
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
			let i = Te(r.el);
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
			let t = U(e, "hui-root");
			if (!t) {
				this.boxes = [], this.draw();
				return;
			}
			let n = !!t.lovelace?.editMode;
			n !== this.lastEdit && (this.lastEdit = n, this.onEdit(n));
			let r = typeof t._curView == "number" ? t._curView : 0;
			r !== this.lastView && (this.lastView = r, this.onView(r));
			let i = [], a = `views[${r}]`;
			H(t, "hui-section").forEach((e, t) => {
				let n = Array.isArray(e.path) ? e.path[e.path.length - 1] : typeof e.index == "number" ? e.index : t;
				typeof n == "number" && (U(e, "hui-grid-section")?.cards ?? []).forEach((e, t) => i.push({
					where: `${a}.sections[${n}].cards[${t}]`,
					el: e
				}));
			});
			let o = U(t, "hui-view-header");
			o?.card && i.push({
				where: `${a}.header.card`,
				el: o.card
			}), (o?.badges ?? U(t, "hui-view-badges")?.badges ?? []).forEach((e, t) => i.push({
				where: `${a}.badges[${t}]`,
				el: e
			})), i.length || ((U(t, "hui-masonry-view") ?? U(t, "hui-panel-view"))?.cards ?? []).forEach((e, t) => i.push({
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
				let i = Te(e.el);
				if (!i) continue;
				let a = we[r.level], o = this.selected === e.where, s = r.level === "ok" ? 1 : 2, c = r.replaced ? "dashed" : "solid", l = r.removed ? "background:repeating-linear-gradient(135deg,rgba(244,67,54,.18) 0 8px,transparent 8px 16px);" : "", u = o ? "box-shadow:0 0 0 3px rgba(3,169,244,.8);" : "";
				if (n.push(`<div style="position:absolute;left:${(i.left - 2) * t}px;top:${(i.top - 2) * t}px;width:${(i.width + 4) * t}px;height:${(i.height + 4) * t}px;border:${s}px ${c} ${a};border-radius:${14 * t}px;box-sizing:border-box;${l}${u}${r.level === "ok" ? "opacity:.45;" : ""}"></div>`), r.level !== "ok" || r.removed || r.replaced) {
					let e = r.replaced ? "→ Kachel" : r.removed ? "entfällt" : String(r.count || "");
					n.push(`<span style="position:absolute;left:${(i.left + 6) * t}px;top:${(i.top + 4) * t}px;border-radius:10px;padding:1px 7px;font:600 11px sans-serif;color:#fff;background:${a};box-shadow:0 1px 3px rgba(0,0,0,.4);">● ${e}</span>`);
				}
			}
			e.innerHTML = n.join("");
		} catch {}
	}
}, W, De = {
	entity: "Entität",
	name: "Name",
	label: "Beschriftung",
	icon: "Symbol",
	color: "Farbe",
	vertical: "Senkrecht (Symbol über Text)",
	show_entity_picture: "Entitätsbild zeigen",
	hide_state: "Zustand ausblenden",
	state_content: "Zustandsinhalt",
	features_position: "Position der Funktionen",
	tap_action: "Antippen",
	hold_action: "Gedrückt halten",
	double_tap_action: "Doppelt antippen",
	icon_tap_action: "Symbol antippen",
	icon_hold_action: "Symbol gedrückt halten",
	icon_double_tap_action: "Symbol doppelt antippen",
	show_icon: "Symbol zeigen",
	show_name: "Name zeigen",
	show_state: "Zustand zeigen",
	heading: "Überschrift",
	heading_style: "Stil",
	clock_size: "Größe",
	clock_style: "Darstellung",
	show_seconds: "Sekunden zeigen",
	no_background: "Ohne Hintergrund",
	show_current: "Aktuelles Wetter",
	show_forecast: "Vorhersage",
	forecast_type: "Vorhersageart",
	forecast_slots: "Anzahl Einträge",
	round_temperature: "Temperatur runden",
	secondary_info_attribute: "Zweite Zeile (Attribut)",
	content: "Inhalt",
	text_only: "Nur Text",
	primary: "Erste Zeile",
	secondary: "Zweite Zeile",
	icon_color: "Symbolfarbe",
	image: "Bild-URL",
	image_entity: "Bild-Entität",
	hash: "Pop-up-Kennung (#…)",
	close_on_click: "Bei Antippen schließen",
	button_action: "Aktion des Buttons",
	columns: "Spalten",
	rows: "Zeilen",
	style: "Darstellung",
	hours_to_show: "Stunden",
	detail: "Detailliert",
	step: "Schrittweite",
	action_name: "Beschriftung",
	title: "Titel",
	path: "Pfad (URL)",
	subview: "Unteransicht",
	max_columns: "Max. Abschnitte nebeneinander",
	text: "Text"
}, Oe = [
	{
		name: "title",
		selector: { text: {} }
	},
	{
		name: "path",
		selector: { text: {} }
	},
	{
		name: "icon",
		selector: { icon: {} }
	},
	{
		name: "subview",
		selector: { boolean: {} }
	},
	{
		name: "max_columns",
		selector: { number: {
			min: 1,
			max: 4,
			mode: "box"
		} }
	}
], ke = [
	[3, "¼"],
	[6, "½"],
	[9, "¾"],
	[12, "ganz"]
], G = (e) => e?.message ?? (typeof e == "string" ? e : JSON.stringify(e)), K = (e) => JSON.parse(JSON.stringify(e));
function q(e, t) {
	for (let n of t) {
		if (e == null) return;
		e = e[n];
	}
	return e;
}
function Ae(e) {
	return e.toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "display";
}
function J(e) {
	let t = {};
	for (let [n, r] of Object.entries(e ?? {})) r === void 0 || r === "" || Array.isArray(r) && !r.length && n !== "cards" || (t[n] = r);
	return t;
}
var je = class extends V {
	constructor() {
		super(), this._started = !1, this._pvAgain = !1, this._label = (e) => e.title ?? De[e.name] ?? e.name, this._devices = [], this._dashboards = [], this._deviceId = "", this._saved = "", this._viewIdx = 0, this._formReady = !1, this._busy = !1, this._pvBusy = !1, this._newTitle = "", this._assignPath = "";
	}
	updated() {
		this.hass && !this._started && (this._started = !0, this._init());
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._pvTimer && clearTimeout(this._pvTimer);
	}
	async _init() {
		try {
			let [e, t, n] = await Promise.all([
				this.hass.callWS({ type: "hapanel/capabilities" }),
				this.hass.callWS({ type: "hapanel/devices" }),
				this.hass.callWS({ type: "lovelace/dashboards/list" })
			]);
			this._caps = e, this._devices = t, this._dashboards = n.filter((e) => e.mode === "storage");
			let r = "";
			try {
				r = localStorage.getItem("hapanel-editor-device") ?? "";
			} catch {}
			let i = t.find((e) => e.device_id === r) ?? t.find((e) => e.online) ?? t[0];
			i && await this._selectDevice(i.device_id);
		} catch (e) {
			this._msg = {
				kind: "error",
				text: `Laden fehlgeschlagen: ${G(e)}`
			};
		}
		this._ensureForm();
	}
	async _ensureForm() {
		try {
			customElements.get("ha-form") || (await ((await (await window.loadCardHelpers?.())?.createCardElement({
				type: "tile",
				entity: "sun.sun"
			}))?.constructor)?.getConfigElement?.(), await Promise.race([customElements.whenDefined("ha-form"), new Promise((e) => setTimeout(e, 8e3))]));
		} catch {}
		this._formReady = !!customElements.get("ha-form"), this._formReady || (this._msg = {
			kind: "error",
			text: "HA-Formulare konnten nicht geladen werden (ha-form fehlt)."
		});
	}
	_dev() {
		return this._devices.find((e) => e.device_id === this._deviceId);
	}
	_dirty() {
		return !!this._cfg && JSON.stringify(this._cfg) !== this._saved;
	}
	async _selectDevice(e) {
		if (this._dirty() && !confirm("Ungespeicherte Änderungen verwerfen?")) return;
		this._deviceId = e;
		try {
			localStorage.setItem("hapanel-editor-device", e);
		} catch {}
		this._cfg = void 0, this._saved = "", this._sel = void 0, this._viewIdx = 0, this._preview = void 0, this._pvErr = void 0;
		let t = this._dev();
		this._newTitle = t ? `Panel ${t.name.split(" · ")[0]}` : "", this._assignPath = "", t?.dashboard && this._dashboards.some((e) => e.url_path === t.dashboard) && await this._loadConfig(t.dashboard);
	}
	async _loadConfig(e) {
		this._busy = !0;
		try {
			let t;
			try {
				t = await this.hass.callWS({
					type: "lovelace/config",
					url_path: e,
					force: !0
				});
			} catch (e) {
				if (e?.code !== "config_not_found") throw e;
				t = { views: [] };
			}
			Array.isArray(t.views) || (t.views = []), t.views.length || t.views.push(this._newView("Start")), this._saved = JSON.stringify(t), this._cfg = K(t), this._schedulePreview(100);
		} catch (t) {
			this._msg = {
				kind: "error",
				text: `Dashboard „${e}“ konnte nicht geladen werden: ${G(t)}`
			};
		} finally {
			this._busy = !1;
		}
	}
	_newView(e) {
		return {
			title: e,
			type: "sections",
			sections: [{
				type: "grid",
				cards: []
			}]
		};
	}
	async _create() {
		if (this._dev() && this._newTitle.trim()) {
			this._busy = !0;
			try {
				let e = `panel-${Ae(this._newTitle)}`, t = 2;
				for (; this._dashboards.some((t) => t.url_path === e);) e = `panel-${Ae(this._newTitle)}-${t++}`;
				await this.hass.callWS({
					type: "lovelace/dashboards/create",
					url_path: e,
					title: this._newTitle.trim(),
					icon: "mdi:tablet-dashboard",
					mode: "storage",
					show_in_sidebar: !1,
					require_admin: !1
				});
				let n = { views: [this._newView("Start")] };
				await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: e,
					config: n
				}), this._dashboards = [...this._dashboards, {
					url_path: e,
					title: this._newTitle.trim(),
					mode: "storage"
				}], await this._assign(e);
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Anlegen fehlgeschlagen: ${G(e)}`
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
				}, await this._loadConfig(e);
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Zuweisen fehlgeschlagen: ${G(e)}`
				};
			}
		}
	}
	async _save() {
		let e = this._dev();
		if (e && this._cfg) {
			this._busy = !0;
			try {
				let t = e.dashboard;
				this._saved && await this.hass.callWS({
					type: "hapanel/backup/save",
					url_path: t,
					config: JSON.parse(this._saved),
					title: this._dashboards.find((e) => e.url_path === t)?.title ?? t,
					reason: "vor Speichern im Builder"
				}), await this.hass.callWS({
					type: "lovelace/config/save",
					url_path: t,
					config: this._cfg
				}), this._saved = JSON.stringify(this._cfg), this._msg = {
					kind: "ok",
					text: "Gespeichert. Das Display lädt das Dashboard neu."
				};
			} catch (e) {
				this._msg = {
					kind: "error",
					text: `Speichern fehlgeschlagen: ${G(e)}`
				};
			} finally {
				this._busy = !1;
			}
		}
	}
	_discard() {
		this._saved && (this._cfg = JSON.parse(this._saved), this._sel = void 0, this._schedulePreview(100));
	}
	_mutate(e, t = 1200) {
		if (!this._cfg) return;
		let n = K(this._cfg);
		e(n), this._cfg = n, this._schedulePreview(t);
	}
	_containers(e, t) {
		return Array.isArray(e?.sections) ? e.sections.map((e, n) => ({
			title: `Abschnitt ${n + 1}`,
			path: [
				"views",
				t,
				"sections",
				n,
				"cards"
			]
		})) : [{
			title: "Karten",
			path: [
				"views",
				t,
				"cards"
			]
		}];
	}
	_addCard(e, t) {
		let n = this._caps?.forms.card_defaults[t];
		n && this._mutate((t) => {
			let r = q(t, e);
			if (!Array.isArray(r)) {
				let n = q(t, e.slice(0, -1));
				n[e[e.length - 1]] = [], r = n[e[e.length - 1]];
			}
			r.push(K(n)), this._sel = {
				kind: "card",
				path: [...e, r.length - 1]
			};
		}, 300);
	}
	_move(e, t) {
		let n = e[e.length - 1], r = e.slice(0, -1);
		this._mutate((i) => {
			let a = q(i, r), o = n + t;
			if (o < 0 || o >= a.length) return;
			let [s] = a.splice(n, 1);
			a.splice(o, 0, s), this._sel && JSON.stringify(this._sel.path) === JSON.stringify(e) && (this._sel = {
				...this._sel,
				path: [...r, o]
			});
		}, 300);
	}
	_remove(e) {
		let t = e[e.length - 1];
		this._mutate((n) => {
			q(n, e.slice(0, -1)).splice(t, 1);
		}, 300), this._sel = void 0;
	}
	_duplicate(e) {
		let t = e[e.length - 1];
		this._mutate((n) => {
			let r = q(n, e.slice(0, -1));
			r.splice(t + 1, 0, K(r[t]));
		}, 300);
	}
	_setAt(e, t) {
		this._mutate((n) => {
			let r = q(n, e.slice(0, -1));
			r[e[e.length - 1]] = t;
		});
	}
	_schedulePreview(e) {
		this._pvTimer && clearTimeout(this._pvTimer), this._pvTimer = window.setTimeout(() => void this._renderPreview(), e);
	}
	async _renderPreview() {
		let e = this._dev();
		if (e && this._cfg) {
			if (this._pvBusy) this._pvAgain = !0;
			else if (!e.online) this._pvErr = "Display nicht verbunden – keine Vorschau.";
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
					this._pvErr = G(e);
				} finally {
					this._pvBusy = !1, this._pvAgain && (this._pvAgain = !1, this._schedulePreview(200));
				}
			}
		}
	}
	_specOf(e) {
		let t = this._caps;
		if (t && e?.type) return e.type === "custom:bubble-card" ? t.bubble[e.card_type || "button"] : t.cards[e.type];
	}
	_selectorFor(e, t, n) {
		let r = this._caps.forms, i = t.values?.[e];
		return i?.allowed ? { select: {
			mode: "dropdown",
			options: [...i.allowed, ...i.partial ?? []]
		} } : e === "entity" && r.card_entity_domain[n] ? { entity: { domain: r.card_entity_domain[n] } } : r.fields[e] ?? { text: {} };
	}
	_schemaFor(e, t) {
		let n = this._caps.forms, r = e.keys.filter((e) => !n.special.includes(e)), i = (r) => {
			let i = n.context[r];
			return {
				name: r,
				selector: this._selectorFor(r, e, t),
				...i ? { context: i } : {}
			};
		}, a = r.filter((e) => !n.advanced.includes(e)).map(i), o = r.filter((e) => n.advanced.includes(e)).map(i);
		return o.length ? [...a, {
			name: "",
			type: "expandable",
			flatten: !0,
			title: "Weitere Optionen",
			schema: o
		}] : a;
	}
	_form(e, t, n) {
		return this._formReady ? M`<ha-form
      .hass=${this.hass}
      .data=${e}
      .schema=${t}
      .computeLabel=${this._label}
      @value-changed=${(e) => n(e.detail.value)}
    ></ha-form>` : M`<div class="hint">Formulare werden geladen …</div>`;
	}
	_domain(e) {
		return e ? e.split(".")[0] : "";
	}
	_featureTypesFor(e) {
		let t = this._caps, n = this._domain(e), r = t.forms.feature_domains;
		return Object.keys(t.features).filter((e) => {
			let t = r[e] ?? Object.entries(r).find(([t]) => t.endsWith("-") && e.startsWith(t))?.[1];
			return !n || !t || t.includes(n);
		});
	}
	_featureSchema(e, t) {
		let n = this._caps, r = n.forms;
		return (n.features[e] ?? []).map((n) => {
			let i = r.feature_field_overrides[e]?.[n] ?? r.feature_fields[n] ?? { text: {} };
			return i.attr_list && (i = { select: {
				multiple: !0,
				mode: "list",
				options: (this.hass.states?.[t ?? ""]?.attributes?.[i.attr_list] ?? []).map((e) => ({
					value: e,
					label: e
				}))
			} }), {
				name: n,
				selector: i
			};
		});
	}
	_cardLabel(e) {
		let t = e?.entity ? this.hass.states?.[e.entity] : void 0, n = typeof e?.name == "string" ? e.name : void 0, r = e?.type === "custom:bubble-card" ? `Bubble ${e.card_type ?? "button"}` : e?.type;
		return `${n ?? e?.heading ?? t?.attributes?.friendly_name ?? e?.entity ?? ""}${n || e?.heading || t || e?.entity ? " · " : ""}${r}`;
	}
	_isSel(e, t) {
		return this._sel?.kind === e && JSON.stringify(this._sel.path) === JSON.stringify(t);
	}
	_rowButtons(e, t) {
		let n = e[e.length - 1];
		return M`<span class="row-btns" @click=${(e) => e.stopPropagation()}>
      <button class="mini" title="nach oben" ?disabled=${n === 0} @click=${() => this._move(e, -1)}>↑</button>
      <button class="mini" title="nach unten" ?disabled=${n >= t - 1} @click=${() => this._move(e, 1)}>↓</button>
      <button class="mini" title="duplizieren" @click=${() => this._duplicate(e)}>⧉</button>
      <button class="mini danger" title="entfernen" @click=${() => this._remove(e)}>✕</button>
    </span>`;
	}
	_renderTree() {
		let e = this._cfg, t = this._viewIdx, n = e.views[t], r = Object.keys(this._caps.forms.card_defaults), i = Array.isArray(n?.badges) ? n.badges : [];
		return M`
      <div class="views">
        ${e.views.map((e, n) => M`<button
            class="tab ${n === t ? "active" : ""}"
            @click=${() => {
			this._viewIdx = n, this._sel = void 0, this._schedulePreview(100);
		}}
          >
            ${e.title || e.path || `Ansicht ${n + 1}`}
          </button>`)}
        <button
          class="tab add"
          title="Ansicht hinzufügen"
          @click=${() => {
			this._mutate((e) => e.views.push(this._newView(`Ansicht ${e.views.length + 1}`)), 300), this._viewIdx = this._cfg.views.length - 1;
		}}
        >
          +
        </button>
      </div>
      <div class="view-head">
        <button class="small ${this._isSel("view", ["views", t]) ? "primary" : ""}" @click=${() => this._sel = {
			kind: "view",
			path: ["views", t]
		}}>
          Ansicht bearbeiten
        </button>
        <button
          class="small"
          ?disabled=${t === 0}
          @click=${() => {
			this._move(["views", t], -1), this._viewIdx = t - 1;
		}}
        >
          ← verschieben
        </button>
        <button
          class="small"
          ?disabled=${t >= e.views.length - 1}
          @click=${() => {
			this._move(["views", t], 1), this._viewIdx = t + 1;
		}}
        >
          verschieben →
        </button>
        <button
          class="small danger"
          ?disabled=${e.views.length < 2}
          @click=${() => {
			confirm("Ansicht mit allen Karten entfernen?") && (this._remove(["views", t]), this._viewIdx = Math.max(0, t - 1));
		}}
        >
          Ansicht entfernen
        </button>
      </div>

      <div class="group">
        <div class="group-head">Badges</div>
        ${i.map((e, n) => M`<div class="item ${this._isSel("badge", [
			"views",
			t,
			"badges",
			n
		]) ? "sel" : ""}" @click=${() => this._sel = {
			kind: "badge",
			path: [
				"views",
				t,
				"badges",
				n
			]
		}}>
            <span class="lbl">${this._cardLabel(e)}</span>${this._rowButtons([
			"views",
			t,
			"badges",
			n
		], i.length)}
          </div>`)}
        <button
          class="small"
          @click=${() => this._mutate((e) => {
			let n = e.views[t];
			Array.isArray(n.badges) || (n.badges = []), n.badges.push(K(this._caps.forms.badge_defaults.entity)), this._sel = {
				kind: "badge",
				path: [
					"views",
					t,
					"badges",
					n.badges.length - 1
				]
			};
		}, 300)}
        >
          + Badge
        </button>
      </div>

      ${this._containers(n, t).map(({ title: i, path: a }, o, s) => {
			let c = q(e, a) ?? [];
			return M`<div class="group">
          <div class="group-head">
            ${i}
            ${Array.isArray(n?.sections) && s.length > 1 ? M`<button
                  class="mini danger"
                  title="Abschnitt entfernen"
                  @click=${() => {
				(!c.length || confirm("Abschnitt mit allen Karten entfernen?")) && this._remove([
					"views",
					t,
					"sections",
					o
				]);
			}}
                >
                  ✕
                </button>` : P}
          </div>
          ${c.map((e, t) => {
				let n = [...a, t], r = !!this._specOf(e);
				return M`<div class="item ${this._isSel("card", n) ? "sel" : ""} ${r ? "" : "bad"}" @click=${() => this._sel = {
					kind: "card",
					path: n
				}}>
              <span class="lbl">${this._cardLabel(e)}</span>${this._rowButtons(n, c.length)}
            </div>`;
			})}
          <select
            class="add"
            .value=${""}
            @change=${(e) => {
				let t = e.target;
				t.value && this._addCard(a, t.value), t.value = "";
			}}
          >
            <option value="">+ Karte …</option>
            ${r.map((e) => M`<option value=${e}>${e}</option>`)}
          </select>
        </div>`;
		})}
      ${Array.isArray(n?.sections) ? M`<button class="small" @click=${() => this._mutate((e) => e.views[t].sections.push({
			type: "grid",
			cards: []
		}), 300)}>+ Abschnitt</button>` : P}
    `;
	}
	_renderInspector() {
		let e = this._sel;
		if (!e) return M`<div class="hint">Karte, Badge oder Ansicht wählen.</div>`;
		let t = q(this._cfg, e.path);
		if (t == null) return M`<div class="hint">Auswahl nicht mehr vorhanden.</div>`;
		if (e.kind === "view") return M`<h3>Ansicht</h3>
        ${this._form(t, Oe, (n) => this._setAt(e.path, {
			...t,
			...J(n)
		}))}`;
		if (e.kind === "badge") {
			let n = this._caps.badges[t.type ?? "entity"];
			return n ? M`<h3>Badge</h3>
        ${this._form(t, this._schemaFor(n, "badge"), (n) => this._setAt(e.path, J({
				...n,
				type: t.type ?? "entity"
			})))}` : M`<div class="msg error">Badge-Typ „${t.type}“ kann das Display nicht.</div>`;
		}
		let n = this._specOf(t);
		if (!n) return M`<h3>${t.type}</h3>
        <div class="msg error">Diese Karte kann das Display nicht darstellen. Im HA-Editor ersetzen oder hier entfernen.</div>`;
		let r = (e) => J({
			...e,
			type: t.type,
			...t.card_type ? { card_type: t.card_type } : {}
		}), i = t.grid_options ?? {};
		return M`<h3>${t.type === "custom:bubble-card" ? `Bubble ${t.card_type ?? "button"}` : t.type}</h3>
      ${this._form(t, this._schemaFor(n, t.type), (n) => this._setAt(e.path, r({
			...n,
			features: t.features,
			grid_options: t.grid_options
		})))}
      ${n.keys.includes("features") ? this._renderFeatures(t, e.path) : P}
      ${Array.isArray(t.cards) ? M`<div class="hint">Enthält ${t.cards.length} Karte(n) – Bearbeiten der inneren Karten folgt.</div>` : P}
      <h4>Größe im Abschnitt</h4>
      <div class="widths">
        ${ke.map(([t, n]) => M`<button
            class="small ${(i.columns ?? 6) === t || t === 12 && i.columns === "full" ? "primary" : ""}"
            @click=${() => this._setAt([...e.path, "grid_options"], {
			...i,
			columns: t
		})}
          >
            ${n}
          </button>`)}
        <label
          >Zeilen
          <input
            type="number"
            min="1"
            max="12"
            .value=${String(i.rows ?? "")}
            placeholder="auto"
            @change=${(t) => {
			let n = parseInt(t.target.value, 10), r = { ...i };
			Number.isFinite(n) && n > 0 ? r.rows = n : delete r.rows, this._setAt([...e.path, "grid_options"], r);
		}}
        /></label>
      </div>`;
	}
	_renderFeatures(e, t) {
		let n = Array.isArray(e.features) ? e.features : [], r = this._featureTypesFor(e.entity), i = [...t, "features"];
		return M`<h4>Funktionen</h4>
      ${n.map((t, r) => {
			let a = this._featureSchema(t.type, e.entity), o = t.type in this._caps.features;
			return M`<div class="feature ${o ? "" : "bad"}">
          <div class="feature-head"><b>${t.type}</b>${o ? P : M` – kann das Display nicht`}${this._rowButtons([...i, r], n.length)}</div>
          ${o && a.length ? this._form(t, a, (e) => this._setAt([...i, r], J({
				...e,
				type: t.type
			}))) : P}
        </div>`;
		})}
      <select
        class="add"
        .value=${""}
        @change=${(e) => {
			let n = e.target, r = n.value;
			n.value = "", r && this._mutate((e) => {
				let n = q(e, t);
				Array.isArray(n.features) || (n.features = []), n.features.push({ type: r });
			}, 300);
		}}
      >
        <option value="">+ Funktion …</option>
        ${r.map((e) => M`<option value=${e}>${e}</option>`)}
      </select>`;
	}
	_renderSetup(e) {
		let t = e.dashboard && this._dashboards.some((t) => t.url_path === e.dashboard);
		return M`<section class="box">
      <h3>Dashboard für ${e.name}</h3>
      <p>${e.dashboard && !t ? M`Das Display ist auf „${e.dashboard}“ eingestellt, das es in HA nicht gibt.` : M`Das Display hat noch kein Dashboard.`}</p>
      <div class="row">
        <input .value=${this._newTitle} placeholder="Titel" @input=${(e) => this._newTitle = e.target.value} />
        <button class="primary" ?disabled=${this._busy || !this._newTitle.trim()} @click=${() => this._create()}>Neu anlegen und zuweisen</button>
      </div>
      <div class="row">
        <select @change=${(e) => this._assignPath = e.target.value}>
          <option value="">– vorhandenes Dashboard –</option>
          ${this._dashboards.map((e) => M`<option value=${e.url_path}>${e.title} (${e.url_path})</option>`)}
        </select>
        <button ?disabled=${this._busy || !this._assignPath} @click=${() => this._assign(this._assignPath)}>Zuweisen</button>
      </div>
    </section>`;
	}
	render() {
		let e = this._dev(), t = e ? this._dashboards.find((t) => t.url_path === e.dashboard) : void 0;
		return M`
      <div class="bar">
        <select @change=${(e) => void this._selectDevice(e.target.value)}>
          ${this._devices.map((e) => M`<option value=${e.device_id} ?selected=${e.device_id === this._deviceId}>${e.online ? "●" : "○"} ${e.name}</option>`)}
        </select>
        ${t ? M`<span class="dash">Dashboard: <b>${t.title}</b> (${t.url_path})</span>
              <select
                title="Anderes Dashboard zuweisen"
                @change=${(e) => {
			let t = e.target, n = t.value;
			t.value = "", n && confirm(`Dem Display „${n}“ zuweisen?`) && this._assign(n);
		}}
              >
                <option value="">Zuweisung ändern …</option>
                ${this._dashboards.filter((e) => e.url_path !== t.url_path).map((e) => M`<option value=${e.url_path}>${e.title}</option>`)}
              </select>` : P}
        <span class="spacer"></span>
        ${this._cfg ? M`<button ?disabled=${!this._dirty() || this._busy} @click=${this._discard}>Verwerfen</button>
              <button class="primary" ?disabled=${!this._dirty() || this._busy} @click=${this._save}>Speichern</button>` : P}
      </div>
      ${this._msg ? M`<div class="msg ${this._msg.kind}" @click=${() => this._msg = void 0}>${this._msg.text}</div>` : P}
      ${this._caps ? e ? this._cfg ? M`<div class="main ${this.narrow ? "narrow" : ""}">
                <section class="box tree">${this._renderTree()}</section>
                <section class="box inspector">${this._renderInspector()}</section>
                <section class="box preview">
                  <div class="pv-head">
                    <span>Echtbild ${this._dirty() ? "(ungespeichert)" : ""}</span>
                    <button class="small" ?disabled=${this._pvBusy} @click=${() => this._schedulePreview(0)}>${this._pvBusy ? "rendert …" : "Neu"}</button>
                  </div>
                  ${this._pvErr ? M`<div class="msg error">${this._pvErr}</div>` : P}
                  ${this._preview ? M`<img class="${this._pvBusy ? "busy" : ""}" src=${this._preview.url} style="aspect-ratio:${this._preview.w}/${this._preview.h}" alt="Echtbild" />` : P}
                </section>
              </div>` : this._busy ? M`<div class="hint">Lädt …</div>` : this._renderSetup(e) : M`<div class="hint">Noch kein Display angemeldet. Die App meldet sich beim Start bei HA an.</div>` : M`<div class="hint">Lädt …</div>`}
    `;
	}
};
W = je, W.properties = {
	hass: { attribute: !1 },
	narrow: { type: Boolean },
	_caps: { state: !0 },
	_devices: { state: !0 },
	_dashboards: { state: !0 },
	_deviceId: { state: !0 },
	_cfg: { state: !0 },
	_saved: { state: !0 },
	_viewIdx: { state: !0 },
	_sel: { state: !0 },
	_formReady: { state: !0 },
	_busy: { state: !0 },
	_msg: { state: !0 },
	_preview: { state: !0 },
	_pvBusy: { state: !0 },
	_pvErr: { state: !0 },
	_newTitle: { state: !0 },
	_assignPath: { state: !0 }
}, W.styles = o`
    :host { display: block; }
    .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
    .bar .spacer { flex: 1; }
    .dash { opacity: 0.85; }
    .main { display: grid; grid-template-columns: minmax(240px, 1fr) minmax(300px, 1.3fr) minmax(260px, 1fr); gap: 12px; align-items: start; }
    .main.narrow { grid-template-columns: 1fr; }
    .box {
      background: var(--card-background-color, #1c1c1c); border-radius: 12px; padding: 12px;
      border: 1px solid var(--divider-color, #333);
    }
    .preview { position: sticky; top: 8px; }
    .preview img { display: block; width: 100%; height: auto; border-radius: 10px; margin-top: 8px; }
    .preview img.busy { opacity: 0.6; }
    .pv-head { display: flex; justify-content: space-between; align-items: center; }
    .views { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 8px; }
    .tab { border-radius: 8px 8px 0 0; }
    .tab.active { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); }
    .view-head { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .group { border-top: 1px solid var(--divider-color, #333); padding: 8px 0; }
    .group-head { font-weight: 600; font-size: 13px; opacity: 0.8; margin-bottom: 6px; display: flex; justify-content: space-between; }
    .item {
      display: flex; align-items: center; gap: 6px; padding: 6px 8px; border-radius: 8px; cursor: pointer; margin-bottom: 4px;
      background: var(--secondary-background-color, #2a2a2a);
    }
    .item.sel { outline: 2px solid var(--primary-color, #03a9f4); }
    .item.bad, .feature.bad { border-left: 3px solid var(--error-color, #f44336); }
    .item .lbl { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; }
    .row-btns { display: inline-flex; gap: 2px; }
    .feature { border: 1px solid var(--divider-color, #333); border-radius: 8px; padding: 6px 8px; margin-bottom: 6px; }
    .feature-head { display: flex; align-items: center; gap: 6px; }
    .feature-head b { flex: 1; font-size: 13px; }
    .widths { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
    .widths input { width: 60px; margin-left: 4px; }
    h3 { margin: 0 0 8px; font-size: 16px; }
    h4 { margin: 14px 0 6px; font-size: 14px; }
    .hint { opacity: 0.7; font-size: 13px; padding: 4px 0; }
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
    button.danger { color: var(--error-color, #f44336); }
    button.small { padding: 4px 8px; font-size: 12px; }
    button.mini { padding: 1px 6px; font-size: 12px; border-radius: 6px; }
    select.add { width: 100%; margin-top: 4px; }
  `, customElements.get("hapanel-editor") || customElements.define("hapanel-editor", je);
// src/hapanel-builder.ts
var Y, X = 56, Z = {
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
var Me = (e) => e?.type === "custom:bubble-card" && e?.card_type === "pop-up";
function Ne(e) {
	let t = e?.type, n = e?.grid_options ?? {}, r = t === "tile" ? 6 : t === "button" || t === "shortcut" ? 3 : 12, i = typeof n.columns == "number" ? n.columns : n.columns === "full" ? 12 : r, a = e?.features?.length ?? 0, o = +(t === "tile" && (a === 0 || e?.features_position === "inline")), s = typeof n.rows == "number" ? n.rows : n.rows === "auto" ? 0 : o;
	return {
		cols: Math.min(12, Math.max(1, i)),
		rows: Math.max(0, s)
	};
}
var Pe = class extends V {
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
		!e || this._mode !== "ha" ? this._overlay && !e && (this._overlay.stop(), this._overlay = void 0, this._overlayFor = "") : this._overlay && this._overlayFor === this._selected || (this._overlay?.stop(), this._overlay = new Ee(e, (e) => {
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
		let e = this._dev(), t = e && e.density ? e.density : 1.5, n = e ? Math.round(e.width / t) : 480, r = (e ? Math.round(e.height / t) : 960) + X, i = Math.min(1, window.innerHeight * .8 / r);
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
		if (!e || !t) return P;
		let n = t.findings.filter((e) => e.level !== "ok"), r = [], i = (e) => {
			e.children.forEach((e) => {
				r.push(...e.findings.filter((e) => e.level !== "ok")), i(e);
			});
		};
		i(t);
		let a = [...n, ...r], o = t.findings.some((e) => e.replacement && e.where === t.where && this._choice[e.where]), s = this._removed(t);
		return M`<div class="hover-tip">
      <div class="tip-head"><span class="tag ${t.level}">${Z[t.level]}</span> <b>${t.label}</b></div>
      ${o ? M`<div class="tip-note">wird auf dem Display als Kachel dargestellt</div>` : P}
      ${s ? M`<div class="tip-note">wird entfernt</div>` : P}
      ${a.length ? M`<ul>
            ${a.slice(0, 8).map((e) => M`<li><span class="dot ${e.level}"></span>${e.message}</li>`)}
            ${a.length > 8 ? M`<li>… ${a.length - 8} weitere – antippen für Details</li>` : P}
          </ul>` : M`<div class="tip-note">Keine Einschränkungen.</div>`}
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
				text: `Prüfung fehlgeschlagen: ${Q(e)}`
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
			this._previewError = Q(e);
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
						label: `${e.label} – ${Q(t)}`,
						url: "",
						width: 1,
						height: 1
					}];
				}
			} catch (e) {
				this._previewError = Q(e);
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
		return M`<li class="finding">
      <label>${e.target ? M`<input
          type="checkbox"
          .checked=${!!this._choice[e.where]}
          @change=${(t) => this._setChoice(e.where, t.target.checked)}
          title=${e.replacement ? "Beim Anwenden als Kachel darstellen" : "Beim Anwenden entfernen"}
        />` : M`<span class="nobox"></span>`}<span class="dot ${e.level}"></span
        ><span>${t ? M`<b>${t}:</b> ` : P}${e.message}</span></label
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
		if (Me(n)) return P;
		let { cols: r, rows: i } = Ne(n), a = t ? "" : `grid-column: span ${r};${i ? `grid-row: span ${i};` : ""}`, o = Array.isArray(n?.visibility) && n.visibility.length > 0, s = e.children.filter((e) => e.kind === "card"), c = n?.type, l = s.length === 0 ? P : c === "horizontal-stack" ? M`<div class="stack h">${s.map((e) => this._cardBox(e, !0))}</div>` : c === "grid" ? M`<div class="stack g" style="grid-template-columns:repeat(${n?.columns ?? 3},1fr)">
                ${s.map((e) => this._cardBox(e, !0))}
              </div>` : M`<div class="stack v">${s.map((e) => this._cardBox(e, !0))}</div>`, u = e.findings.filter((e) => e.level !== "ok").length;
		return M`<div class="card ${this._cls(e)}" style=${a} @click=${(t) => this._select(e, t)}>
      <div class="ctitle">
        <span class="dot ${e.level}"></span>
        <span class="clabel">${e.label}</span>
        ${o ? M`<span class="badge" title="Sichtbarkeitsbedingung">bedingt</span>` : P}
        ${u ? M`<span class="badge">${u}</span>` : P}
      </div>
      ${l}
    </div>`;
	}
	_popups(e, t = []) {
		for (let n of e.children) n.kind === "card" && Me(this._get(n.path)) ? t.push(n) : this._popups(n, t);
		return t;
	}
	_renderView(e) {
		let t = this._get(e.path) ?? {}, n = e.children.find((e) => e.kind === "header"), r = e.children.find((e) => e.kind === "badges"), i = e.children.find((e) => e.kind === "footer"), a = e.children.filter((e) => e.kind === "section"), o = t?.header?.badges_position === "top", s = this._dev(), c = s ? Math.round(s.width / (s.density || 1)) : 480, l = c <= 600 ? 8 : 32, u = (t.sections ?? []).map((e) => Math.max(1, e?.column_span ?? 1)).reduce((e, t) => e + t, 0), d = Math.min(Math.max(1, Math.floor((c + l) / (320 + l))), Math.max(1, t.max_columns ?? 4)), f = u > 0 ? Math.min(d, u) : 1, p = r ? M`<div class="badges">
          ${r.children.map((e) => M`<span class="pill ${this._cls(e)}" @click=${(t) => this._select(e, t)}
              ><span class="dot ${e.level}"></span>${e.label.replace(/^Badge /, "")}</span
            >`)}
        </div>` : P, m = n?.children.find((e) => e.kind === "card"), h = this._popups(e);
		return M`
      <div class="viewhint">
        Raster für ${s ? s.name : "480 dp Breite"} · ${c} dp · ${f} Spalte${f > 1 ? "n" : ""}
      </div>
      ${o ? p : P}
      ${m ? M`<div class="headercard">${this._cardBox(m, !0)}</div>` : P}
      ${o ? P : p}
      <div class="sections" style="grid-template-columns:repeat(${f},minmax(0,1fr))">
        ${a.map((e) => {
			let t = this._get(e.path) ?? {}, n = Math.min(f, Math.max(1, t.column_span ?? 1)), r = e.findings.filter((e) => e.level !== "ok").length;
			return M`<div class="section ${this._sel === e.where ? "selected" : ""}" style="grid-column: span ${n}">
            ${r || (t.visibility?.length ?? 0) ? M`<div class="shead" @click=${(t) => this._select(e, t)}>
                  <span class="dot ${e.findings.length ? e.level : "ok"}"></span>${e.label}
                  ${t.visibility?.length ? M`<span class="badge">bedingt</span>` : P}
                </div>` : P}
            <div class="grid">${e.children.map((e) => this._cardBox(e))}</div>
          </div>`;
		})}
      </div>
      ${i ? M`<div class="footer">
            <div class="flabel">Fußzeile</div>
            ${i.children.filter((e) => e.kind === "card").map((e) => this._cardBox(e, !0))}
          </div>` : P}
      ${h.length ? M`<div class="popups">
            <div class="flabel">Pop-ups (erscheinen auf Tipp)</div>
            ${h.map((e) => M`<div class="section popup ${this._cls(e)}">
                <div class="shead" @click=${(t) => this._select(e, t)}>
                  <span class="dot ${e.level}"></span>${e.label}
                </div>
                <div class="grid">${e.children.map((e) => this._cardBox(e))}</div>
              </div>`)}
          </div>` : P}
    `;
	}
	_renderGeneral(e) {
		let t = [
			...this._analysis.tree.findings.map((e) => this._finding(e, "Dashboard")),
			...e.findings.map((e) => this._finding(e, "Ansicht")),
			...e.children.filter((e) => e.kind === "header" || e.kind === "footer" || e.kind === "badges").flatMap((e) => e.findings.map((t) => this._finding(t, e.label)))
		];
		return t.length ? M`<div class="general"><div class="flabel">Dashboard und Ansicht</div><ul>${t}</ul></div>` : P;
	}
	_renderDetail() {
		let e = this._sel ? this._nodes.get(this._sel) : void 0;
		if (!e) return M`<p class="hint">Karte, Badge oder Abschnitt antippen, um Details zu sehen.</p>`;
		let t = this._findingsDeep(e);
		return M`<div class="detail">
      <div class="dhead">
        <span class="tag ${e.level}">${Z[e.level]}</span>
        <b>${e.label}</b>
        <code>${e.where}</code>
        <button class="icon small" @click=${() => this._sel = void 0} title="Schließen">✕</button>
      </div>
      ${t.length ? M`<ul>${t}</ul>` : M`<p class="hint">Keine Hinweise – wird so dargestellt.</p>`}
    </div>`;
	}
	_renderPreview() {
		let e = this._dev(), t = this._preview, n = t ? Math.round((Date.now() - t.at) / 1e3) : 0;
		return M`<section class="card-box preview">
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
          ${this._devices.length ? this._devices.map((e) => M`<option value=${e.device_id} ?selected=${e.device_id === this._device}>
                  ${e.online ? "●" : "○"} ${e.name}
                </option>`) : M`<option value="">– kein Display angemeldet –</option>`}
        </select>
        <button ?disabled=${!e || this._previewBusy || !this._analysis} @click=${() => this._schedulePreview(0)}>
          Neu laden
        </button>
      </div>
      ${e ? M`<p class="hint">
            ${e.model} · ${e.width}×${e.height} px · Dichte ${e.density} · App ${e.app_version}
            ${e.online ? "" : " · nicht verbunden"}
          </p>` : M`<p class="hint">Displays erscheinen hier, sobald HA Panel ab Version 0.8 mit HA verbunden ist.</p>`}
      ${this._previewError ? M`<div class="msg error">${this._previewError}</div>` : P}
      <div class="shot ${this._previewBusy || this._previewStale ? "stale" : ""}">
        ${t ? M`<img src=${t.url} alt="Echtbild vom Display" style="aspect-ratio:${t.width}/${t.height}" />` : M`<div class="empty">${this._previewBusy ? "Display rendert …" : "Noch kein Bild"}</div>`}
        ${this._previewBusy ? M`<div class="spinner">Display rendert …</div>` : P}
      </div>
      ${t ? M`<p class="hint">
            Entwurf, Ansicht ${t.view + 1}, volle Höhe · gerendert in ${(t.ms / 1e3).toFixed(1)} s · vor ${n} s
            ${this._previewStale && !this._previewBusy ? " · wird aktualisiert" : ""}
          </p>` : P}
      <div class="row wrap">
        <button ?disabled=${!e || this._galleryBusy || !this._analysis} @click=${() => this._loadGallery(!1)}>
          Pop-ups dieser Ansicht
        </button>
        <button ?disabled=${!e || this._galleryBusy || !this._analysis} @click=${() => this._loadGallery(!0)}>
          Alle Ansichten
        </button>
        ${this._galleryBusy ? M`<span class="hint">Display rendert ${this._gallery.length + 1}. Bild …</span>` : P}
      </div>
      ${this._gallery.map((e) => M`<div class="gallery-item">
          <p class="hint"><b>${e.label}</b></p>
          ${e.url ? M`<img src=${e.url} alt=${e.label} style="aspect-ratio:${e.width}/${e.height}" />` : P}
        </div>`)}
    </section>`;
	}
	_head() {
		let e = this._analysis;
		return M`<div class="toolbar">
      ${this.narrow ? M`<button class="icon" @click=${this._toggleMenu} title="Menü">☰</button>` : P}
      <h1>Panel-Builder</h1>
      <span class="tabs-top">
        <button class="small ${this._tab === "build" ? "primary" : ""}" @click=${() => this._tab = "build"}>Bauen</button>
        <button class="small ${this._tab === "check" ? "primary" : ""}" @click=${() => this._tab = "check"}>Prüfen</button>
      </span>
      ${e && this._tab === "check" ? M`<span class="ver">geprüft gegen HA Panel ${e.app_version}</span>` : P}
    </div>`;
	}
	render() {
		if (this._tab === "build") return M`${this._head()}
        <div class="content"><hapanel-editor .hass=${this.hass} .narrow=${this.narrow}></hapanel-editor></div>`;
		let e = this._analysis, t = this._views(), n = t.find((e) => e.path[1] === this._viewIdx) ?? t[0], r = this._changeCount();
		return M`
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
              ${this._dashboards.map((e) => M`<option value=${e.url_path} ?selected=${e.url_path === this._selected}>
                  ${e.title} (${e.url_path})
                </option>`)}
            </select>
            <button class="primary" ?disabled=${!this._selected || this._busy} @click=${() => this._analyze()}>
              ${e ? "Neu prüfen" : "Prüfen"}
            </button>
          </div>
          ${e ? M`<div class="chips">
                <span class="chip">${e.summary.cards} Karten</span>
                ${[
			"ok",
			"partial",
			"superfluous",
			"unsupported"
		].map((t) => M`<span class="chip"><span class="dot ${t}"></span>${e.summary.cards_by_level[t]} ${Z[t]}</span>`)}
                <span class="chip">${r} Änderung(en) markiert</span>
                <button class="small" @click=${() => this._setAll("superfluous", !0)}>Überflüssiges markieren</button>
                <button class="small" @click=${() => this._setAll("all", !1)}>Keine</button>
              </div>` : M`<p class="hint">
                Zeigt das Dashboard so, wie es aufgebaut ist, markiert was HA Panel nicht darstellen kann, und holt
                ein Echtbild vom Display.
              </p>`}
        </section>

        ${this._message ? M`<div class="msg ${this._message.kind}">${this._message.text}</div>` : P}

        ${e && n ? M`<div class="main">
              <div class="left">
                <section class="card-box">
                  <div class="row">
                    <button class="small ${this._mode === "ha" ? "primary" : ""}" @click=${() => this._mode = "ha"}>HA-Dashboard</button>
                    <button class="small ${this._mode === "schema" ? "primary" : ""}" @click=${() => this._mode = "schema"}>Schema</button>
                    ${this._mode === "ha" ? M`<button
                            class="small ${this._interactive ? "primary" : ""}"
                            title="Aus: Antippen wählt die Karte aus und löst nichts aus. Im HA-Bearbeitungsmodus wirkt das Antippen immer wie gewohnt."
                            @click=${() => {
			this._interactive = !this._interactive;
		}}
                          >
                            Bedienen: ${this._interactive ? "an" : "aus"}
                          </button>
                          <span class="hint">Prüfen: Antippen wählt aus, nichts wird ausgelöst. Ansichten wechseln und Bearbeiten über die HA-Kopfleiste; im Bearbeitungsmodus reagiert das Dashboard normal.</span>` : P}
                  </div>
                  ${this._mode === "ha" ? M`${this._layerMsg ? M`<div class="msg info">${this._layerMsg}</div>` : P}
                        ${(() => {
			let e = this._frameSize();
			return M`<div class="frame-wrap" style="width:${e.w * e.s}px;height:${e.h * e.s}px">
                            <iframe
                              class="ha"
                              src=${this._frameUrl || this._frameSrc()}
                              style="width:${e.w}px;height:${e.h}px;transform:scale(${e.s})"
                              title="HA-Dashboard"
                            ></iframe>
                            <div class="marks" style="clip-path:inset(${X * e.s}px 0 0 0)"></div>
                            ${this._interactive || this._haEdit ? P : M`<div
                                  class="shield"
                                  style="top:${X * e.s}px"
                                  @pointerdown=${(e) => this._shieldDown(e)}
                                  @pointermove=${(t) => this._shieldMove(t, e.s)}
                                  @pointerup=${(t) => this._shieldUp(t, e.s)}
                                  @wheel=${(t) => this._shieldWheel(t, e.s)}
                                  @pointerleave=${() => this._setHover(void 0)}
                                ></div>`}
                            ${this._renderHover()}
                          </div>`;
		})()}` : M`<div class="tabs">
                    ${t.map((e) => {
			let t = this._get(e.path) ?? {};
			return M`<button
                        class="tab ${e === n ? "active" : ""}"
                        @click=${() => {
				this._viewIdx = e.path[1], this._sel = void 0, this._schedulePreview(0);
			}}
                      >
                        <span class="dot ${e.level}"></span>${t.title ?? t.path ?? `Ansicht ${e.path[1] + 1}`}${t.subview ? M`<span class="sub">Unteransicht</span>` : P}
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
		].map((e) => M`<span><span class="dot ${e}"></span>${Z[e]}</span>`)}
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
              ${this._backups.length ? M`<ul class="backups">
                    ${this._backups.map((e) => M`<li>
                        <span>${this._date(e.created)} · ${e.reason}</span>
                        <button ?disabled=${this._busy} @click=${() => this._restore(e)}>Wiederherstellen</button>
                      </li>`)}
                  </ul>` : M`<p class="hint">Noch keine Sicherung für dieses Dashboard.</p>`}
            </section>` : P}
      </div>
    `;
	}
};
Y = Pe, Y.properties = {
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
}, Y.styles = o`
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
  `, customElements.get("hapanel-builder") || customElements.define("hapanel-builder", Pe);
