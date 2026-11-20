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
})(e) : e, { is: l, defineProperty: u, getOwnPropertyDescriptor: d, getOwnPropertyNames: ee, getOwnPropertySymbols: te, getPrototypeOf: ne } = Object, f = globalThis, re = f.trustedTypes, ie = re ? re.emptyScript : "", ae = f.reactiveElementPolyfillSupport, p = (e, t) => e, m = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? ie : null;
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
}, oe = (e, t) => !l(e, t), se = {
	attribute: !0,
	type: String,
	converter: m,
	reflect: !1,
	useDefault: !1,
	hasChanged: oe
};
Symbol.metadata ??= Symbol("metadata"), f.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var h = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = se) {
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
		return this.elementProperties.get(e) ?? se;
	}
	static _$Ei() {
		if (this.hasOwnProperty(p("elementProperties"))) return;
		let e = ne(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(p("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(p("properties"))) {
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
			let i = (n.converter?.toAttribute === void 0 ? m : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? m : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? oe)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
h.elementStyles = [], h.shadowRootOptions = { mode: "open" }, h[p("elementProperties")] = /* @__PURE__ */ new Map(), h[p("finalized")] = /* @__PURE__ */ new Map(), ae?.({ ReactiveElement: h }), (f.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/lit-html/lit-html.js
var g = globalThis, _ = (e) => e, v = g.trustedTypes, y = v ? v.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, b = "$lit$", x = `lit$${Math.random().toFixed(9).slice(2)}$`, ce = "?" + x, le = `<${ce}>`, S = document, C = () => S.createComment(""), w = (e) => e === null || typeof e != "object" && typeof e != "function", T = Array.isArray, ue = (e) => T(e) || typeof e?.[Symbol.iterator] == "function", E = "[ 	\n\f\r]", D = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, O = /-->/g, de = />/g, k = RegExp(`>|${E}(?:([^\\s"'>=/]+)(${E}*=${E}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), A = /'/g, j = /"/g, fe = /^(?:script|style|textarea|title)$/i, M = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), N = Symbol.for("lit-noChange"), P = Symbol.for("lit-nothing"), pe = /* @__PURE__ */ new WeakMap(), F = S.createTreeWalker(S, 129);
function I(e, t) {
	if (!T(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return y === void 0 ? t : y.createHTML(t);
}
var me = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = D;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === D ? c[1] === "!--" ? o = O : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = k) : (fe.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = k) : o = de : o === k ? c[0] === ">" ? (o = i ?? D, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? k : c[3] === "\"" ? j : A) : o === j || o === A ? o = k : o === O || o === de ? o = D : (o = k, i = void 0);
		let d = o === k && e[t + 1].startsWith("/>") ? " " : "";
		a += o === D ? n + le : l >= 0 ? (r.push(s), n.slice(0, l) + b + n.slice(l) + x + d) : n + x + (l === -2 ? t : d);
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
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(b)) {
					let t = u[o++], n = i.getAttribute(e).split(x), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? ge : r[1] === "?" ? _e : r[1] === "@" ? ve : B
					}), i.removeAttribute(e);
				} else e.startsWith(x) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (fe.test(i.tagName)) {
					let e = i.textContent.split(x), t = e.length - 1;
					if (t > 0) {
						i.textContent = v ? v.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], C()), F.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], C());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === ce) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(x, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += x.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = S.createElement("template");
		return n.innerHTML = e, n;
	}
};
function R(e, t, n = e, r) {
	if (t === N) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = w(t) ? void 0 : t._$litDirective$;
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
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? S).importNode(t, !0);
		F.currentNode = r;
		let i = F.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new z(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new ye(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = F.nextNode(), a++);
		}
		return F.currentNode = S, r;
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
		e = R(this, e, t), w(e) ? e === P || e == null || e === "" ? (this._$AH !== P && this._$AR(), this._$AH = P) : e !== this._$AH && e !== N && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? ue(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== P && w(this._$AH) ? this._$AA.nextSibling.data = e : this.T(S.createTextNode(e)), this._$AH = e;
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
		let t = pe.get(e.strings);
		return t === void 0 && pe.set(e.strings, t = new L(e)), t;
	}
	k(t) {
		T(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(C()), this.O(C()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = _(e).nextSibling;
			_(e).remove(), e = t;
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
		this.type = 1, this._$AH = P, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = P;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = R(this, e, t, 0), a = !w(e) || e !== this._$AH && e !== N, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = R(this, r[n + o], t, o), s === N && (s = this._$AH[o]), a ||= !w(s) || s !== this._$AH[o], s === P ? e = P : e !== P && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === P ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, ge = class extends B {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === P ? void 0 : e;
	}
}, _e = class extends B {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== P);
	}
}, ve = class extends B {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = R(this, e, t, 0) ?? P) === N) return;
		let n = this._$AH, r = e === P && n !== P || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== P && (n === P || r);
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
}, be = g.litHtmlPolyfillSupport;
be?.(L, z), (g.litHtmlVersions ??= []).push("3.3.3");
var xe = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new z(t.insertBefore(C(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, V = globalThis, H = class extends h {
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
		return N;
	}
};
H._$litElement$ = !0, H.finalized = !0, V.litElementHydrateSupport?.({ LitElement: H });
var Se = V.litElementPolyfillSupport;
Se?.({ LitElement: H }), (V.litElementVersions ??= []).push("4.2.2");
// ../custom_components/hapanel/translations/de.json
var Ce = {
	backup_not_found: { message: "Sicherung nicht gefunden" },
	request_unknown: { message: "Auftrag unbekannt oder abgelaufen" },
	config_missing: { message: "config fehlt" },
	device_unknown: { message: "Display unbekannt" },
	device_offline: { message: "Display ist nicht verbunden" },
	device_timeout: { message: "Display hat nicht rechtzeitig geantwortet" },
	device_error: { message: "Display meldet einen Fehler: {error}" },
	dashboard_not_found: { message: "Dashboard gibt es nicht" },
	app_url_path_missing: { message: "Display: Dashboard-Pfad fehlt" },
	app_busy: { message: "Display rendert gerade eine andere Vorschau" },
	app_no_dashboard: { message: "Auf dem Display ist kein Dashboard geladen" },
	app_screen_failed: { message: "Display konnte den Bildschirm nicht aufnehmen: {detail}" },
	app_build_failed: { message: "Display konnte die Ansicht nicht aufbauen: {detail}" },
	app_render_failed: { message: "Display konnte die Ansicht nicht rendern: {detail}" },
	app_popup_missing: { message: "Pop-up {detail} gibt es in dieser Ansicht nicht" },
	app_theme_failed: { message: "Display konnte das Theme nicht speichern: {detail}" },
	device_rejected: { message: "Das Display wurde abgelehnt" },
	device_app_too_old: { message: "Neue Displays brauchen HA Panel 1.04 oder neuer" }
}, we = {
	backup_not_found: { message: "Backup not found" },
	request_unknown: { message: "Request unknown or expired" },
	config_missing: { message: "config is missing" },
	device_unknown: { message: "Unknown display" },
	device_offline: { message: "Display is not connected" },
	device_timeout: { message: "Display did not respond in time" },
	device_error: { message: "Display reported an error: {error}" },
	dashboard_not_found: { message: "Dashboard does not exist" },
	app_url_path_missing: { message: "Display: dashboard path is missing" },
	app_busy: { message: "Display is rendering another preview" },
	app_no_dashboard: { message: "No dashboard loaded on the display" },
	app_screen_failed: { message: "Display could not capture the screen: {detail}" },
	app_build_failed: { message: "Display could not build the view: {detail}" },
	app_render_failed: { message: "Display could not render the view: {detail}" },
	app_popup_missing: { message: "Pop-up {detail} is not in this view" },
	app_theme_failed: { message: "Display could not save the theme: {detail}" },
	device_rejected: { message: "The display was rejected" },
	device_app_too_old: { message: "New displays need HA Panel 1.04 or later" }
}, U = {
	title: "Wall displays",
	menu: "Menu",
	devices_failed: "Could not load the displays: {err}",
	no_dashboard: "no dashboard",
	app_version: "App {version}",
	sync: "Sync display",
	theme: "Theme",
	theme_default: "Default",
	mode_auto: "Automatic",
	mode_light: "Light",
	theme_auto_hint: "Automatic follows the “Dark mode” switch of the display – in the browser the light/dark mode of the operating system plays this role",
	mode_dark: "Dark",
	theme_effective: "shows: {theme}, {mode}",
	theme_failed: "Could not set the theme: {err}",
	theme_old_app: "Theme: app 0.27 or newer required",
	theme_cardmod_short: "card-mod theme",
	theme_cardmod: "This theme styles cards with card-mod CSS. The display only takes over its colour variables.",
	screenshot: "Screenshot",
	screenshot_busy: "Screenshot …",
	no_device: "No display has registered yet.",
	no_assigned: "No dashboard is assigned to this display (device → select “Dashboard”).",
	ha_dashboard: "HA dashboard",
	back: "← Back to the dashboard",
	tab_checklist: "Checklist",
	tab_screen: "Live screen",
	tab_display: "Display",
	state_online: "connected",
	state_offline: "disconnected",
	grp_view: "Display",
	grp_screen: "Screen",
	grp_brightness: "Brightness",
	grp_state: "Status",
	grp_diag: "Diagnostics",
	se_label: "ShellyElevate:",
	se_ok: "settings fit",
	se_conflicts: "settings interfere – see Repairs",
	se_unreadable: "settings not readable",
	se_not_found: "no ShellyElevate device found",
	se_no_info: "display did not report network data",
	se_none: "not checked (display offline?)",
	open_se_device: "ShellyElevate device",
	open_device: "Device page",
	open_repairs: "Repairs",
	cards_unavailable: "Home Assistant cards are not available here – use the device page.",
	display_no_entities: "No entities for this display yet.",
	screenshot_alt: "Screenshot of the display",
	no_screenshot: "No screenshot yet.",
	view_n: "View {n}",
	view: "View",
	subview: "Subview",
	popups: "Pop-ups:",
	close: "close",
	not_connected: "Display not connected.",
	navigate_failed: "Display could not switch: {err}",
	screenshot_failed: "Screenshot failed: {err}",
	editor_failed: "Could not open the editor – please click the element in edit mode.",
	loading: "Loading …",
	checklist_failed: "Could not load the checklist: {err}",
	level_unsupported: "Error",
	level_partial: "Warning",
	level_superfluous: "Note",
	level_ok: "ok",
	count_unsupported: {
		one: "{n} error",
		other: "{n} errors"
	},
	count_partial: {
		one: "{n} warning",
		other: "{n} warnings"
	},
	count_superfluous: {
		one: "{n} note",
		other: "{n} notes"
	},
	checked_meta: "“{title}” · checked against HA Panel {version} · {time}",
	show_notes: "Show notes",
	recheck: "Check again",
	apply: "Apply",
	apply_n: {
		one: "Apply {n} action",
		other: "Apply {n} actions"
	},
	no_findings: "No open findings.",
	ignored_n: "Ignored ({n})",
	unignore: "Show again",
	unignore_all: "Show all again",
	edit: "✎ Edit",
	edit_title: "Open in the HA editor (viewer)",
	tip: "Tip: {hint}",
	hidden: "hidden",
	hidden_when: "Currently hidden – visible when {cond}",
	cond_is: "{entity} is {state}",
	cond_is_not: "{entity} is not {state}",
	cond_user: "only for certain users",
	cond_and: "all of: {list}",
	cond_or: "one of: {list}",
	cond_not: "not all of: {list}",
	action_none: "– none –",
	action_replace: "Show as tile",
	action_remove: "Remove",
	action_remove_card: "Remove entire card",
	action_remove_badge: "Remove entire badge",
	action_ignore: "Ignore",
	confirm_fix: {
		one: "Save {n} change to dashboard “{title}”?\nA backup is created first.",
		other: "Save {n} changes to dashboard “{title}”?\nA backup is created first."
	},
	applied: {
		one: "{n} action done.",
		other: "{n} actions done."
	},
	applied_backup: {
		one: "{n} action done (backup created).",
		other: "{n} actions done (backup created)."
	},
	apply_failed: "Applying failed: {err}",
	place_dashboard: "Dashboard",
	place_theme: "Theme",
	place_popup: "Pop-up {hash}",
	place_view_settings: "View (settings)",
	place_badge: "Badge",
	place_header: "Title",
	place_footer: "Footer",
	place_cards: "Cards",
	place_section: "Section {n}",
	kind_view: "View",
	kind_badge: "{type} badge",
	kind_badge_entity: "Entity badge",
	kind_bubble: "Bubble {type}",
	kind_template: "{kind} (template)",
	type_tile: "Tile",
	type_markdown: "Markdown",
	type_heading: "Heading",
	type_thermostat: "Thermostat",
	type_weather_forecast: "Weather",
	"type_weather-forecast": "Weather",
	type_button: "Button",
	type_entities: "Entities",
	type_entity: "Entity",
	type_clock: "Clock",
	"type_vertical-stack": "Stack (vertical)",
	"type_horizontal-stack": "Stack (horizontal)",
	type_grid: "Grid",
	type_conditional: "Conditional",
	type_picture: "Picture",
	"type_custom:mushroom-template-card": "Mushroom template",
	"type_custom:mushroom-chips-card": "Mushroom chips"
}, Te = {
	title: "Wanddisplays",
	menu: "Menü",
	devices_failed: "Displays konnten nicht geladen werden: {err}",
	no_dashboard: "kein Dashboard",
	app_version: "App {version}",
	sync: "Display mitschalten",
	theme: "Theme",
	theme_default: "Standard",
	mode_auto: "Automatisch",
	mode_light: "Hell",
	theme_auto_hint: "Automatisch folgt dem Schalter „Dunkelmodus“ des Displays – im Browser übernimmt diese Rolle der Hell/Dunkel-Modus des Betriebssystems",
	mode_dark: "Dunkel",
	theme_effective: "zeigt: {theme}, {mode}",
	theme_failed: "Theme konnte nicht gesetzt werden: {err}",
	theme_old_app: "Theme: App ab 0.27 nötig",
	theme_cardmod_short: "card-mod-Theme",
	theme_cardmod: "Dieses Theme gestaltet Karten mit card-mod-CSS. Das Display übernimmt nur die Farbvariablen.",
	screenshot: "Screenshot",
	screenshot_busy: "Screenshot …",
	no_device: "Noch kein Display angemeldet.",
	no_assigned: "Dem Display ist kein Dashboard zugewiesen (Gerät → Auswahl „Dashboard“).",
	ha_dashboard: "HA-Dashboard",
	back: "← Zurück zum Dashboard",
	tab_checklist: "Prüfliste",
	tab_screen: "Echtbild",
	tab_display: "Display",
	state_online: "verbunden",
	state_offline: "getrennt",
	grp_view: "Anzeige",
	grp_screen: "Bildschirm",
	grp_brightness: "Helligkeit",
	grp_state: "Zustand",
	grp_diag: "Diagnose",
	se_label: "ShellyElevate:",
	se_ok: "Einstellungen passen",
	se_conflicts: "Einstellungen stören – siehe Reparaturen",
	se_unreadable: "Einstellungen nicht lesbar",
	se_not_found: "kein ShellyElevate-Gerät gefunden",
	se_no_info: "Display hat keine Netzdaten gemeldet",
	se_none: "nicht geprüft (Display offline?)",
	open_se_device: "ShellyElevate-Gerät",
	open_device: "Geräteseite",
	open_repairs: "Reparaturen",
	cards_unavailable: "HA-Karten sind hier nicht verfügbar – bitte die Geräteseite nutzen.",
	display_no_entities: "Für dieses Display gibt es noch keine Entitäten.",
	screenshot_alt: "Screenshot vom Display",
	no_screenshot: "Noch kein Screenshot.",
	view_n: "Ansicht {n}",
	view: "Ansicht",
	subview: "Unteransicht",
	popups: "Pop-ups:",
	close: "schließen",
	not_connected: "Display nicht verbunden.",
	navigate_failed: "Display konnte nicht umschalten: {err}",
	screenshot_failed: "Screenshot fehlgeschlagen: {err}",
	editor_failed: "Editor konnte nicht geöffnet werden – Element bitte im Bearbeitungsmodus anklicken.",
	loading: "Lädt …",
	checklist_failed: "Prüfliste konnte nicht geladen werden: {err}",
	level_unsupported: "Fehler",
	level_partial: "Warnung",
	level_superfluous: "Hinweis",
	level_ok: "ok",
	count_unsupported: "{n} Fehler",
	count_partial: {
		one: "{n} Warnung",
		other: "{n} Warnungen"
	},
	count_superfluous: {
		one: "{n} Hinweis",
		other: "{n} Hinweise"
	},
	checked_meta: "„{title}“ · geprüft gegen HA Panel {version} · {time}",
	show_notes: "Hinweise zeigen",
	recheck: "Neu prüfen",
	apply: "Anwenden",
	apply_n: {
		one: "{n} Aktion anwenden",
		other: "{n} Aktionen anwenden"
	},
	no_findings: "Keine offenen Befunde.",
	ignored_n: "Ignoriert ({n})",
	unignore: "Wieder anzeigen",
	unignore_all: "Alle wieder anzeigen",
	edit: "✎ Bearbeiten",
	edit_title: "Im Viewer im HA-Editor öffnen",
	tip: "Tipp: {hint}",
	hidden: "ausgeblendet",
	hidden_when: "Aktuell ausgeblendet – sichtbar, wenn {cond}",
	cond_is: "{entity} ist {state}",
	cond_is_not: "{entity} ist nicht {state}",
	cond_user: "nur für bestimmte Benutzer",
	cond_and: "alle: {list}",
	cond_or: "eine davon: {list}",
	cond_not: "nicht alle: {list}",
	action_none: "– keine –",
	action_replace: "Als Kachel darstellen",
	action_remove: "Entfernen",
	action_remove_card: "Ganze Karte entfernen",
	action_remove_badge: "Ganzen Badge entfernen",
	action_ignore: "Ignorieren",
	confirm_fix: {
		one: "{n} Änderung am Dashboard „{title}“ speichern?\nVorher wird eine Sicherung angelegt.",
		other: "{n} Änderungen am Dashboard „{title}“ speichern?\nVorher wird eine Sicherung angelegt."
	},
	applied: {
		one: "{n} Aktion ausgeführt.",
		other: "{n} Aktionen ausgeführt."
	},
	applied_backup: {
		one: "{n} Aktion ausgeführt (Sicherung angelegt).",
		other: "{n} Aktionen ausgeführt (Sicherung angelegt)."
	},
	apply_failed: "Anwenden fehlgeschlagen: {err}",
	place_dashboard: "Dashboard",
	place_theme: "Theme",
	place_popup: "Pop-up {hash}",
	place_view_settings: "Ansicht (Einstellungen)",
	place_badge: "Badge",
	place_header: "Titel",
	place_footer: "Fußzeile",
	place_cards: "Karten",
	place_section: "Abschnitt {n}",
	kind_view: "Ansicht",
	kind_badge: "{type}-Badge",
	kind_badge_entity: "Entität-Badge",
	kind_bubble: "Bubble-{type}",
	kind_template: "{kind} (Vorlage)",
	type_tile: "Kachel",
	type_markdown: "Markdown",
	type_heading: "Überschrift",
	type_thermostat: "Thermostat",
	type_weather_forecast: "Wetter",
	"type_weather-forecast": "Wetter",
	type_button: "Button",
	type_entities: "Entitäten",
	type_entity: "Entität",
	type_clock: "Uhr",
	"type_vertical-stack": "Stapel (vertikal)",
	"type_horizontal-stack": "Stapel (horizontal)",
	type_grid: "Raster",
	type_conditional: "Bedingt",
	type_picture: "Bild",
	"type_custom:mushroom-template-card": "Mushroom-Vorlage",
	"type_custom:mushroom-chips-card": "Mushroom-Chips"
}, W = "en", G = {
	en: U,
	de: Te
}, Ee = Object.fromEntries(Object.entries(/* #__PURE__ */ Object.assign({
	"../../../custom_components/hapanel/translations/de.json": Ce,
	"../../../custom_components/hapanel/translations/en.json": we
})).map(([e, t]) => [e.replace(/^.*\/|\.json$/g, ""), Object.fromEntries(Object.entries(t ?? {}).map(([e, t]) => [`err_${e}`, t.message ?? ""]))]));
function De(e) {
	let t = String(e?.locale?.language ?? e?.language ?? W).replace("_", "-");
	if (t in G) return t;
	let n = t.split("-")[0].toLowerCase();
	return n in G ? n : W;
}
function Oe(e, t) {
	return t ? e.replace(/\{(\w+)\}/g, (e, n) => n in t ? String(t[n]) : e) : e;
}
function ke(e, t, n) {
	if (typeof e == "string") return e;
	let r = Number(n?.n);
	return e[Number.isFinite(r) ? new Intl.PluralRules(t).select(r) : "other"] ?? e.other;
}
function K(e, t) {
	let n = e;
	return (n?.translation_key ? t.opt(`err_${n.translation_key}`, n.translation_placeholders ?? {}) : void 0) ?? n?.message ?? (typeof e == "string" ? e : JSON.stringify(e));
}
var Ae = /* @__PURE__ */ new Map();
function je(e) {
	let t = De(e), n = Ae.get(t);
	if (n) return n;
	let r = {
		...Ee[t],
		...G[t]
	}, i = {
		...Ee[W],
		...U
	}, a = (e, n) => {
		let a = r[e], o = a ?? i[e];
		return o === void 0 ? void 0 : Oe(ke(o, a ? t : W, n), n);
	}, o = ((e, t) => a(e, t) ?? e);
	return o.lang = t, o.opt = a, Ae.set(t, o), o;
}
// src/checklist.ts
var q, Me = ["card", "badge"], J = {
	unsupported: {
		cls: "err",
		order: 0
	},
	partial: {
		cls: "warn",
		order: 1
	},
	superfluous: {
		cls: "info",
		order: 2
	},
	ok: {
		cls: "ok",
		order: 3
	}
}, Ne = (e) => e.key ?? `${e.where}|${e.message}`, Pe = (e) => [...new Map(e.map((e) => [JSON.stringify(e), e])).values()], Y = (e, t) => t.reduce((e, t) => e?.[t], e), Fe = (e) => e?.type === "custom:bubble-card" && e?.card_type === "pop-up";
function Ie(e, t) {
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
			let r = (t.conditions ?? []).map((t) => Ie(e, t));
			return r.includes(void 0) ? void 0 : n === "and" ? r.every(Boolean) : n === "or" ? r.some(Boolean) : !r.every(Boolean);
		}
		default: return;
	}
}
function Le(e, t, n) {
	let r = e?.states?.[t];
	try {
		if (r && typeof e?.formatEntityState == "function") return String(e.formatEntityState(r, String(n)));
	} catch {}
	return String(n);
}
function Re(e, t, n) {
	let r = (t) => e?.states?.[t]?.attributes?.friendly_name ?? t, i = n?.condition ?? (n?.entity ? "state" : "");
	if (i === "state") {
		let i = [n.state ?? n.state_not].flat().map((t) => Le(e, n.entity, t));
		return t(n.state == null ? "cond_is_not" : "cond_is", {
			entity: r(n.entity),
			state: i.join(" / ")
		});
	}
	return i === "numeric_state" ? `${r(n.entity)}${n.above == null ? "" : ` > ${n.above}`}${n.below == null ? "" : ` < ${n.below}`}` : i === "user" ? t("cond_user") : i === "and" || i === "or" || i === "not" ? t(i === "and" ? "cond_and" : i === "or" ? "cond_or" : "cond_not", { list: (n.conditions ?? []).map((n) => Re(e, t, n)).join("; ") }) : String(i);
}
var ze = class extends H {
	_userLang() {
		return String(this.hass?.locale?.language ?? this.hass?.language ?? "en");
	}
	get _t() {
		return je(this.hass);
	}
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
		e.has("deviceId") && this.deviceId && this.hass && (this._choice = {}, this._load()), e.has("hass") && !this._unsub && this._subscribe(), e.has("hass") && this._report && this._lang !== this._userLang() && this._load();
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
			let t = this._userLang();
			this._lang = t, this._report = await this.hass.callWS({
				type: "hapanel/report",
				device_id: this.deviceId,
				refresh: e,
				language: t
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
				text: this._t("checklist_failed", { err: K(e, this._t) })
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
				key: Ne(n)
			});
			t.children.forEach((e) => n(e, r));
		};
		for (let n of t.findings) n.level !== "ok" && e.push({
			view: this._t("place_dashboard"),
			node: t,
			f: n,
			key: Ne(n)
		});
		return t.children.forEach((e) => n(e, e.label)), e;
	}
	_actions(e) {
		let t = e.f, n = this._t, r = [["", n("action_none")]];
		return t.target && t.replacement && r.push(["replace", n("action_replace")]), t.target && r.push(["remove", n("action_remove")]), Me.includes(e.node.kind) && e.node.path.length && r.push(["remove_node", n(e.node.kind === "badge" ? "action_remove_badge" : "action_remove_card")]), r.push(["ignore", n("action_ignore")]), r;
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
		if (!n.length || confirm(this._t("confirm_fix", {
			n: n.length,
			title: e.title
		}))) {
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
					remove: Pe(n.flatMap((e) => this._choice[e.key] === "remove_node" ? [e.node.path] : this._choice[e.key] === "remove" && e.f.target ? [e.f.target] : [])),
					replace: n.filter((e) => this._choice[e.key] === "replace").map((e) => ({
						path: e.f.target,
						card: e.f.replacement
					}))
				}), this._choice = {}, this._msg = {
					kind: "ok",
					text: this._t(n.length ? "applied_backup" : "applied", { n: t.length })
				}, await this._load(!0);
			} catch (e) {
				this._msg = {
					kind: "error",
					text: this._t("apply_failed", { err: K(e, this._t) })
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
				text: K(e, this._t)
			};
		}
	}
	_place(e) {
		let t = this._cfg, n = this._t;
		if (e[0] === "theme") return n("place_theme");
		if (e[0] !== "views") return n("place_dashboard");
		let r = Y(t, e.slice(0, 2));
		for (let r = e.length; r > 2; r--) {
			let i = Y(t, e.slice(0, r));
			if (Fe(i)) return n("place_popup", { hash: i.hash ?? "" }).trim();
		}
		switch (e[2]) {
			case void 0: return n("place_view_settings");
			case "badges": return n("place_badge");
			case "header": return n("place_header");
			case "footer": return n("place_footer");
			case "cards": return n("place_cards");
			case "sections": {
				let t = Number(e[3]), i = r?.sections?.[t], a = (i?.cards ?? []).find((e) => e?.type === "heading" && e.heading)?.heading ?? i?.title;
				return `${n("place_section", { n: t + 1 })}${a ? ` · ${a}` : ""}`;
			}
			default: return String(e[2]);
		}
	}
	_name(e) {
		let t = Y(this._cfg, e.node.path), n = e.node.label, r = this._t, i = n.split(" · ")[0];
		if (!t || typeof t != "object") return {
			name: n.split(" · ")[1] ?? i,
			kind: i
		};
		let a;
		a = e.node.kind === "badge" ? t.type && t.type !== "entity" ? r("kind_badge", { type: `${t.type[0].toUpperCase()}${t.type.slice(1)}` }) : r("kind_badge_entity") : e.node.kind === "view" ? r("kind_view") : t.type === "custom:bubble-card" ? r("kind_bubble", { type: t.card_type === "pop-up" ? "Pop-up" : (t.card_type ?? "button").replace(/^./, (e) => e.toUpperCase()) }) : r.opt(`type_${t.type}`) ?? String(t.type ?? i);
		let o = (e) => typeof e == "string" ? this.hass?.states?.[e]?.attributes?.friendly_name ?? e : void 0, s = (e) => typeof e == "string" && e.trim() && !/{{|{%/.test(e) ? e.trim() : void 0, c = [
			t.tap_action,
			t.badge_action,
			t.button_action?.tap_action
		].find((e) => e?.navigation_path)?.navigation_path;
		return {
			name: s(t.name) ?? s(t.heading) ?? s(t.primary) ?? s(t.title) ?? o(t.entity) ?? (Fe(t) ? t.hash : void 0) ?? s(t.text) ?? (s(t.content) ? t.content.replace(/[#*_>`]/g, "").trim().split("\n")[0].slice(0, 40) : void 0) ?? (typeof t.content == "string" ? r("kind_template", { kind: a }) : void 0) ?? (c ? `→ ${c}` : void 0) ?? a,
			kind: a
		};
	}
	_hidden(e) {
		let t = this._cfg;
		if (t) for (let n = e.length; n >= 2; n--) {
			let r = Y(t, e.slice(0, n));
			if (!r || typeof r != "object" || Array.isArray(r)) continue;
			let i = [...Array.isArray(r.visibility) ? r.visibility : [], ...r.type === "conditional" && Array.isArray(r.conditions) ? r.conditions : []];
			for (let e of i) if (Ie(this.hass, e) === !1) return this._t("hidden_when", { cond: Re(this.hass, this._t, e) });
		}
	}
	_row(e, t) {
		let n = this._t, r = J[e.f.level], { name: i, kind: a } = this._name(e), o = this._hidden(e.node.path);
		return M`<div class="row ${r.cls} ${t ? "ignored" : ""}">
      <span class="chip ${r.cls}">${n(`level_${e.f.level}`)}</span>
      <div class="txt">
        <div class="lbl">
          <span class="place">${this._place(e.node.path)}</span>
          <span class="name">${i}</span>
          ${a === i ? P : M`<span class="kind">${a}</span>`}
          ${o ? M`<span class="hidtxt" title=${o}><ha-icon class="hid" icon="mdi:eye-off-outline"></ha-icon> ${n("hidden")}</span>` : P}
        </div>
        <div class="message">${e.f.message}</div>
        ${e.f.hint ? M`<div class="hint2">${n("tip", { hint: e.f.hint })}</div>` : P}
      </div>
      ${e.node.kind === "theme" ? P : M`<button class="small" title=${n("edit_title")} @click=${() => this._openEditor(e.node)}>${n("edit")}</button>`}
      ${t ? M`<button class="small" @click=${() => this._unignore([e.key])}>${n("unignore")}</button>` : M`<select
            .value=${this._choice[e.key] ?? ""}
            @change=${(t) => this._choice = {
			...this._choice,
			[e.key]: t.target.value
		}}
          >
            ${this._actions(e).map(([t, n]) => M`<option value=${t} ?selected=${(this._choice[e.key] ?? "") === t}>${n}</option>`)}
          </select>`}
    </div>`;
	}
	render() {
		let e = this._t, t = this._report;
		if (!t) return M`<div class="hint">${e("loading")}</div>`;
		if (t.error) return M`<div class="msg error">${t.error}</div>`;
		let n = new Set(t.ignored), r = this._rows().sort((e, t) => J[e.f.level].order - J[t.f.level].order), i = r.filter((e) => !n.has(e.key) && (this._showInfo || e.f.level !== "superfluous")), a = r.filter((e) => n.has(e.key)), o = (e) => r.filter((t) => !n.has(t.key) && t.f.level === e).length, s = [...new Set(i.map((e) => e.view))], c = this._pending().length;
		return M`
      <div class="head">
        <span class="chip err">${e("count_unsupported", { n: o("unsupported") })}</span>
        <span class="chip warn">${e("count_partial", { n: o("partial") })}</span>
        <span class="chip info">${e("count_superfluous", { n: o("superfluous") })}</span>
        <span class="meta">${e("checked_meta", {
			title: t.title,
			version: t.analysis?.app_version ?? "",
			time: t.checked ? new Date(t.checked).toLocaleString(e.lang) : ""
		})}</span>
        <span class="spacer"></span>
        <label><input type="checkbox" .checked=${this._showInfo} @change=${(e) => this._showInfo = e.target.checked} /> ${e("show_notes")}</label>
        <button class="small" ?disabled=${this._busy} @click=${() => this._load(!0)}>${e("recheck")}</button>
        <button class="primary" ?disabled=${this._busy || !c} @click=${this._apply}>${c ? e("apply_n", { n: c }) : e("apply")}</button>
      </div>
      ${this._msg ? M`<div class="msg ${this._msg.kind}" @click=${() => this._msg = void 0}>${this._msg.text}</div>` : P}
      ${i.length ? s.map((e) => M`<section class="group">
              <h3><span>${e}</span></h3>
              ${i.filter((t) => t.view === e).map((e) => this._row(e, !1))}
            </section>`) : M`<div class="msg ok">${e("no_findings")}</div>`}
      ${a.length ? M`<section class="group">
            <h3 class="toggle" @click=${() => this._showIgnored = !this._showIgnored}>${this._showIgnored ? "▾" : "▸"} ${e("ignored_n", { n: a.length })}</h3>
            ${this._showIgnored ? M`${a.map((e) => this._row(e, !0))}
                  <button class="small" @click=${() => this._unignore(a.map((e) => e.key))}>${e("unignore_all")}</button>` : P}
          </section>` : P}
    `;
	}
};
q = ze, q.properties = {
	hass: { attribute: !1 },
	deviceId: { type: String },
	_report: { state: !0 },
	_choice: { state: !0 },
	_busy: { state: !0 },
	_msg: { state: !0 },
	_showInfo: { state: !0 },
	_showIgnored: { state: !0 },
	_cfg: { state: !0 }
}, q.styles = o`
    :host { display: block; max-width: 1000px; }
    .head { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; margin-bottom: 12px; position: sticky; top: 0; z-index: 1;
      background: var(--ha-card-background, var(--card-background-color, #1c1c1c)); padding: 12px 0; }
    .meta { color: var(--secondary-text-color); font-size: 15px; }
    .spacer { flex: 1; }
    .group { margin: 16px 0; }
    h3 { font-size: 17px; font-weight: 500; margin: 0 0 8px; display: flex; align-items: center; gap: 10px; }
    h3 > span { opacity: 0.85; }
    h3.toggle { cursor: pointer; }
    .row { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 12px 14px; border-radius: 10px; margin-bottom: 8px;
      background: var(--secondary-background-color, #2a2a2a); border: 1px solid var(--divider-color, #333); }
    .row.ignored { opacity: 0.55; }
    .txt { flex: 1; min-width: 0; }
    .lbl { font-size: 16px; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .message { font-size: 15px; margin-top: 4px; }
    .hint2 { font-size: 14px; color: var(--secondary-text-color); margin-top: 4px; }
    .lbl { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; white-space: normal; }
    .place { font-weight: 400; opacity: 0.7; }
    .place::after { content: "›"; margin-left: 6px; }
    .kind { font-size: 13px; font-weight: 400; color: var(--secondary-text-color); border: 1px solid var(--divider-color, #444); border-radius: 6px; padding: 1px 6px; }
    .hid { --mdc-icon-size: 18px; opacity: 0.7; }
    .hidtxt { font-size: 13px; font-weight: 400; color: var(--secondary-text-color); cursor: help; display: inline-flex; align-items: center; gap: 2px; }
    .chip { font-size: 14px; font-weight: 500; padding: 4px 10px; border-radius: 14px; white-space: nowrap; color: #fff; }
    .chip.err { background: var(--error-color, #f44336); }
    .chip.warn { background: var(--warning-color, #ff9800); }
    .chip.info { background: var(--disabled-color, #757575); }
    .hint { color: var(--secondary-text-color); font-size: 16px; padding: 16px 0; }
    .msg { padding: 12px 14px; border-radius: 10px; margin: 8px 0; cursor: pointer; font-size: 15px; }
    .msg.error { background: rgba(244, 67, 54, 0.18); }
    .msg.ok { background: rgba(76, 175, 80, 0.18); }
    button, select {
      font: inherit; font-size: 15px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 10px; padding: 8px 14px; min-height: 40px; cursor: pointer;
    }
    button:disabled { opacity: 0.45; cursor: default; }
    button.primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button.small { padding: 8px 12px; font-size: 15px; }
    label { font-size: 15px; }
  `, customElements.get("hapanel-checklist") || customElements.define("hapanel-checklist", ze);
// src/hapanel-builder.ts
var X;
async function Be() {
	let e = window;
	if (!e.loadCardHelpers) try {
		await Promise.race([customElements.whenDefined("partial-panel-resolver"), new Promise((e) => setTimeout(e, 3e3))]);
		let e = document.createElement("partial-panel-resolver");
		e.hass = { panels: { tmp: {
			url_path: "tmp",
			component_name: "lovelace"
		} } };
		try {
			await e._updateRoutes();
		} catch {}
		await e.routerOptions?.routes?.tmp?.load?.(), await Promise.race([customElements.whenDefined("hui-view"), new Promise((e) => setTimeout(e, 5e3))]);
	} catch {}
	return e.loadCardHelpers ? e.loadCardHelpers() : void 0;
}
var Ve = [
	["grp_view", [
		"dashboard",
		"night_mode",
		"density"
	]],
	["grp_screen", [
		"screen",
		"screen_saver",
		"screen_saver_delay",
		"wake_on_touch",
		"wake_on_proximity",
		"screen_wake",
		"screen_sleep"
	]],
	["grp_brightness", [
		"auto_brightness",
		"min_brightness",
		"lux_dark",
		"lux_bright"
	]],
	["grp_state", [
		"connected",
		"problems",
		"app_ram",
		"app_cpu",
		"ram",
		"loadavg"
	]],
	["grp_diag", ["debug_prefetch"]]
];
function Z(e, t) {
	for (let n of e ?? []) n && typeof n == "object" && (n.type === "custom:bubble-card" && n.card_type === "pop-up" && typeof n.hash == "string" && t.push(n.hash.replace(/^#/, "")), Array.isArray(n.cards) && Z(n.cards, t), n.card && typeof n.card == "object" && Z([n.card], t));
}
var He = "\n  .header, .toolbar { display: none !important; }\n  #view, hui-view-container { padding-top: 0 !important; margin-top: 0 !important; }\n  :host { --header-height: 0px !important; }\n";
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
	get _t() {
		return je(this.hass);
	}
	constructor() {
		super(), this._themeDefaults = {
			light: "default",
			dark: ""
		}, this._started = !1, this._shotAgain = !1, this._cards = [], this._cardsKey = "", this._cardsBuilding = !1, this._devices = [], this._themes = {}, this._themeBusy = !1, this._deviceId = "", this._src = "", this._outside = !1, this._sync = !0, this._busy = !1, this._loc = "", this._views = [], this._side = "check";
	}
	updated() {
		this.hass && !this._started && (this._started = !0, this._init());
		let e = this._dev();
		e && this._syncCards(e);
	}
	async _syncCards(e) {
		let t = this.renderRoot?.querySelector(".cards");
		if (!t) return;
		let n = this._t, r = Ve.map(([t, n]) => [t, n.map((t) => e.entities?.[t]).filter((e) => !!e)]).filter(([, e]) => e.length), i = `${e.device_id}|${n.lang}|${JSON.stringify(r)}`;
		if (i === this._cardsKey && t.childElementCount) for (let e of this._cards) e.hass = this.hass;
		else if (!this._cardsBuilding) {
			this._cardsBuilding = !0;
			try {
				if (!r.length) t.textContent = n("display_no_entities"), this._cards = [];
				else {
					let e = await Be();
					if (!e) throw Error("loadCardHelpers");
					let i = await Promise.all(r.map(([t, r]) => e.createCardElement({
						type: "entities",
						title: n(t),
						entities: r
					})));
					for (let e of i) e.hass = this.hass;
					t.replaceChildren(...i), this._cards = i;
				}
				this._cardsKey = i;
			} catch {
				t.textContent = n("cards_unavailable"), this._cards = [], this._cardsKey = i;
			} finally {
				this._cardsBuilding = !1;
			}
		}
	}
	_navigateHa(e) {
		history.pushState(null, "", e), window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: !1 } }));
	}
	_renderDisplay(e) {
		let t = this._t, n = e.elevate, r = n?.status || "none", i = r === "conflicts" || r === "unreadable";
		return M`<div class="drow">${this._renderTheme(e)}</div>
      ${n ? M`<div class="drow">
            <span>${t("se_label")}</span>
            <span class=${i ? "warn" : "meta"}>${t("se_" + r)}${n.entry ? ` · ${n.entry}` : ""}</span>
            ${n.device_id ? M`<button @click=${() => this._navigateHa(`/config/devices/device/${n.device_id}`)}>${t("open_se_device")}</button>` : P}
            ${i ? M`<button @click=${() => this._navigateHa("/config/repairs")}>${t("open_repairs")}</button>` : P}
          </div>` : P}
      ${e.ha_device_id ? M`<div class="drow"><button @click=${() => this._navigateHa(`/config/devices/device/${e.ha_device_id}`)}>${t("open_device")}</button></div>` : P}
      <div class="cards"></div>`;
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
			try {
				let e = await this.hass.callWS({ type: "frontend/get_themes" });
				this._themes = e?.themes ?? {}, this._themeDefaults = {
					light: e?.default_theme || "default",
					dark: e?.default_dark_theme || ""
				};
			} catch {
				this._themes = {};
			}
			let e = "";
			try {
				e = localStorage.getItem("hapanel-compare-device") ?? "";
			} catch {}
			let t = new URLSearchParams(location.search).get("device") ?? "", n = this._devices.find((e) => e.device_id === t) ?? this._devices.find((t) => t.device_id === e) ?? this._devices.find((e) => e.online) ?? this._devices[0];
			n && this._select(n.device_id);
		} catch (e) {
			this._err = this._t("devices_failed", { err: K(e, this._t) });
		}
	}
	async _setTheme(e, t, n) {
		this._themeBusy = !0;
		try {
			await this.hass.callWS({
				type: "hapanel/device/set_theme",
				device_id: e.device_id,
				theme: t,
				mode: n
			}), await new Promise((e) => setTimeout(e, 600)), this._devices = await this.hass.callWS({ type: "hapanel/devices" });
		} catch (e) {
			this._err = this._t("theme_failed", { err: K(e, this._t) });
		} finally {
			this._themeBusy = !1;
		}
	}
	_hasModes(e) {
		let t = e || this._themeDefaults.light;
		if (t === "default" || !e && this._themeDefaults.dark) return !0;
		let n = this._themes[t]?.modes;
		return !!n && "light" in n && "dark" in n;
	}
	_renderTheme(e) {
		let t = this._t, n = e.theme;
		if (!n) return M`<span class="meta">${t("theme_old_app")}</span>`;
		let r = Object.keys(this._themes).sort((e, t) => e.localeCompare(t)), i = n.theme || "", a = i && Object.keys(this._themes[i] ?? {}).some((e) => e.startsWith("card-mod")), o = !e.online || this._themeBusy;
		return M`<label class="theme">${t("theme")}
        <select ?disabled=${o} @change=${(t) => {
			let r = t.target.value;
			this._setTheme(e, r, this._hasModes(r) ? n.mode : "auto");
		}}>
          <option value="" ?selected=${i === ""}>${t("theme_default")}</option>
          ${r.map((e) => M`<option value=${e} ?selected=${e === i}>${e}</option>`)}
          ${i && !r.includes(i) ? M`<option value=${i} selected>${i}</option>` : P}
        </select>
        ${this._hasModes(i) ? M`<select ?disabled=${o} @change=${(t) => this._setTheme(e, i, t.target.value)}>
              ${[
			"auto",
			"light",
			"dark"
		].map((e) => M`<option value=${e} ?selected=${e === n.mode}>${t(`mode_${e}`)}</option>`)}
            </select>` : P}</label>
      ${n.effective !== (i || "default") || n.mode === "auto" ? M`<span class="meta" title=${n.mode === "auto" && this._hasModes(i) ? t("theme_auto_hint") : ""}>${t("theme_effective", {
			theme: n.effective === "default" ? t("theme_default") : n.effective,
			mode: t(n.dark ? "mode_dark" : "mode_light")
		})}</span>` : P}
      ${a ? M`<span class="meta warn" title=${t("theme_cardmod")}>⚠ ${t("theme_cardmod_short")}</span>` : P}`;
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
			this._editReq = void 0, this._err = this._t("editor_failed");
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
				Z(e.cards ?? [], n);
				for (let t of e.sections ?? []) Z(t.cards ?? [], n);
				return e.header?.card && Z([e.header.card], n), {
					idx: t,
					title: e.title || e.path || this._t("view_n", { n: t + 1 }),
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
			let a = n.lovelace?.editMode ? "" : He;
			i.textContent !== a && (i.textContent = a);
		} catch {}
	}
	async _navigate(e) {
		let t = this._dev();
		if (!t?.online) this._err = this._t("not_connected");
		else try {
			await this.hass.callWS({
				type: "hapanel/device/navigate",
				device_id: t.device_id,
				path: e
			}), this._scheduleShot(700);
		} catch (e) {
			this._err = this._t("navigate_failed", { err: K(e, this._t) }), this._scheduleShot(300);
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
					this._err = this._t("screenshot_failed", { err: K(e, this._t) });
				} finally {
					this._busy = !1, this._shotAgain && (this._shotAgain = !1, this._scheduleShot(200));
				}
			}
		}
	}
	_size(e) {
		let t = e.density || 1.5, n = Math.round(e.width / t), r = Math.round(e.height / t), i = Math.min(1, (window.innerHeight - 290) / r);
		return {
			w: n,
			h: r,
			s: Math.max(.4, Math.round(i * 1e3) / 1e3)
		};
	}
	_renderNav() {
		if (!this._views.length) return P;
		let e = this._t, t = this._curView(), n = this._loc.split("#")[1] ?? "";
		return M`<div class="nav">
      ${this._views.map((n) => M`<button class="${t?.idx === n.idx ? "on" : ""} ${n.subview ? "sub" : ""}" title=${e(n.subview ? "subview" : "view")} @click=${() => this._go(n.path)}>
          ${n.subview ? "↳ " : ""}${n.title}
        </button>`)}
    </div>
    ${t?.popups.length ? M`<div class="nav pops">
          <span class="lbl">${e("popups")}</span>
          ${t.popups.map((e) => M`<button class=${n === e ? "on" : ""} @click=${() => this._go(t.path, e)}>#${e}</button>`)}
          ${n ? M`<button @click=${() => this._go(t.path)}>${e("close")}</button>` : P}
        </div>` : P}`;
	}
	render() {
		let e = this._t, t = this._dev(), n = t ? this._size(t) : void 0, r = (e, t, n) => M`<button class=${this._side === e ? "on" : ""} @click=${n}>${t}</button>`;
		return M`
      <header class="card head">
        ${this.narrow ? M`<button class="icon" title=${e("menu")} @click=${() => this.dispatchEvent(new Event("hass-toggle-menu", {
			bubbles: !0,
			composed: !0
		}))}>☰</button>` : P}
        <h1>${e("title")}</h1>
        <select class="dev" @change=${(e) => this._select(e.target.value)}>
          ${this._devices.map((e) => M`<option value=${e.device_id} ?selected=${e.device_id === this._deviceId}>${e.name.split(" · ")[0]}</option>`)}
        </select>
        ${t ? M`<span class="chip ${t.online ? "ok" : "off"}">${e(t.online ? "state_online" : "state_offline")}</span>
              <span class="meta">${this._dash(t) || e("no_dashboard")} · ${e("app_version", { version: t.app_version })}</span>` : P}
        <span class="spacer"></span>
        ${t ? M`<label class="switch"><input type="checkbox" .checked=${this._sync} @change=${(e) => this._sync = e.target.checked} /> ${e("sync")}</label>` : P}
      </header>
      ${this._err ? M`<div class="msg" @click=${() => this._err = void 0}>${this._err}</div>` : P}
      ${t ? this._dash(t) ? M`<div class="pair">
              <section class="card col">
                <div class="card-head">
                  <h2>${e("ha_dashboard")}</h2>
                  <span class="spacer"></span>
                  ${this._outside ? M`<button class="primary" @click=${() => this._home()}>${e("back")}</button>` : P}
                </div>
                ${this._renderNav()}
                <div class="box" style="width:${n.w * n.s}px;height:${n.h * n.s}px">
                  <iframe src=${this._src} style="width:${n.w}px;height:${n.h}px;transform:scale(${n.s})" title=${e("ha_dashboard")}></iframe>
                </div>
              </section>
              <section class="card col side">
                <div class="card-head">
                  <span class="seg">
                    ${r("check", e("tab_checklist"), () => this._side = "check")}
                    ${r("shot", e("tab_screen"), () => this._showShot())}
                    ${r("display", e("tab_display"), () => this._side = "display")}
                  </span>
                  <span class="spacer"></span>
                  ${this._side === "shot" ? M`${this._shot ? M`<span class="meta">${new Date(this._shot.at).toLocaleTimeString(e.lang)}</span>` : P}
                        <button ?disabled=${this._busy} @click=${() => this._takeShot()}>${e(this._busy ? "screenshot_busy" : "screenshot")}</button>` : P}
                </div>
                ${this._side === "check" ? M`<div class="list" style="height:${n.h * n.s}px">
                      <hapanel-checklist
                        .hass=${this.hass}
                        .deviceId=${t.device_id}
                        @open-editor=${(e) => this._openEditor(e.detail.view, e.detail.path)}
                      ></hapanel-checklist>
                    </div>` : this._side === "display" ? M`<div class="list disp" style="height:${n.h * n.s}px">${this._renderDisplay(t)}</div>` : M`<div class="box shot" style="width:${n.w * n.s}px;height:${n.h * n.s}px">
                        ${this._shot ? M`<img class=${this._busy ? "busy" : ""} src=${this._shot.url} alt=${e("screenshot_alt")} />` : M`<div class="hint">${e("no_screenshot")}</div>`}
                      </div>`}
              </section>
            </div>` : M`<div class="card hint">${e("no_assigned")}</div><section class="card"><div class="disp">${this._renderDisplay(t)}</div></section>` : M`<div class="card hint">${e("no_device")}</div>`}
    `;
	}
};
X = $, X.properties = {
	hass: { attribute: !1 },
	narrow: { type: Boolean },
	_devices: { state: !0 },
	_themes: { state: !0 },
	_themeBusy: { state: !0 },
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
}, X.styles = o`
    :host {
      display: block; min-height: 100vh; box-sizing: border-box; padding: 16px;
      background: var(--primary-background-color); color: var(--primary-text-color);
      font-family: var(--ha-font-family-body, Roboto, sans-serif); font-size: 16px; line-height: 1.4;
    }
    .card {
      background: var(--ha-card-background, var(--card-background-color, #1c1c1c));
      border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--divider-color, #333));
      border-radius: var(--ha-card-border-radius, 12px); padding: 16px; box-sizing: border-box; margin-bottom: 16px;
    }
    .head { display: flex; flex-wrap: wrap; gap: 12px 16px; align-items: center; }
    h1 { font-size: 24px; font-weight: 400; margin: 0 8px 0 0; }
    h2 { font-size: 18px; font-weight: 500; margin: 0; }
    .meta { color: var(--secondary-text-color); font-size: 15px; }
    .spacer { flex: 1; }
    .chip { font-size: 14px; font-weight: 500; padding: 4px 12px; border-radius: 16px; }
    .chip.ok { background: rgba(76, 175, 80, 0.2); color: var(--success-color, #4caf50); }
    .chip.off { background: rgba(158, 158, 158, 0.2); color: var(--secondary-text-color); }
    .pair { display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-start; }
    .col { margin-bottom: 0; }
    .side { flex: 1; min-width: 380px; }
    .card-head { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 12px; min-height: 40px; }
    .list { overflow: auto; border-radius: 10px; border: 1px solid var(--divider-color, #444); padding: 0 16px; box-sizing: border-box; }
    .box { position: relative; overflow: hidden; border-radius: 10px; border: 1px solid var(--divider-color, #444); background: #000; }
    iframe { border: 0; transform-origin: 0 0; display: block; background: var(--primary-background-color); }
    .shot img { display: block; width: 100%; height: 100%; object-fit: contain; object-position: top; }
    .shot img.busy { opacity: 0.6; }
    .hint { color: var(--secondary-text-color); font-size: 16px; padding: 16px; }
    .msg { padding: 12px 16px; border-radius: 10px; margin: 0 0 16px; background: rgba(244, 67, 54, 0.18); cursor: pointer; }
    .nav { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; align-items: center; }
    .nav button.on, .seg button.on, button.primary {
      background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent;
    }
    .nav button.sub { font-style: italic; }
    .nav .lbl { color: var(--secondary-text-color); font-size: 15px; }
    .seg { display: inline-flex; border: 1px solid var(--divider-color, #444); border-radius: 10px; overflow: hidden; }
    .seg button { border: 0; border-radius: 0; min-width: 110px; }
    .seg button + button { border-left: 1px solid var(--divider-color, #444); }
    button, select {
      font: inherit; font-size: 15px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 10px; padding: 8px 16px; min-height: 40px; cursor: pointer;
    }
    select.dev { font-size: 17px; min-width: 220px; }
    button.icon { min-width: 40px; padding: 8px; }
    button:disabled { opacity: 0.45; cursor: default; }
    label { font-size: 15px; }
    label.switch { display: inline-flex; gap: 8px; align-items: center; cursor: pointer; }
    label.switch input { width: 20px; height: 20px; }
    label.theme { display: inline-flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .warn { color: var(--warning-color, #ffa600); }
    .disp { padding: 16px; }
    .drow { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; font-size: 16px; margin-bottom: 16px; }
    .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px; align-items: start; }
  `, customElements.get("hapanel-builder") || customElements.define("hapanel-builder", $);
export { $ as HaPanelCompare };
