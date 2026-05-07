import {
  ArrowLeft,
  BadgeIndianRupee,
  CakeSlice,
  Clapperboard,
  Coffee,
  HeartPulse,
  Info,
  MapPin,
  Salad,
  Search,
  ShieldCheck,
  ShoppingBag,
  Sparkles,
  Star,
  Store,
  Tags,
  Utensils,
} from "lucide-react";
import React from "react";
import { useEffect, useMemo, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000";
const BUDGETS = [50, 100, 150, 250, 500, 750, 1000];

const categoryIcons = {
  bakery: CakeSlice,
  mall: ShoppingBag,
  theatre: Clapperboard,
  restaurant: Utensils,
};

const categoryLabels = {
  bakery: "Bakery",
  mall: "Shopping Mall",
  theatre: "Theatre",
  restaurant: "Restaurant",
};

const recommendationCards = [
  ["healthyChoice", "Healthy Pick", "healthy", HeartPulse],
  ["bestTaste", "Best Taste", "taste", Sparkles],
  ["budgetSaver", "Budget Saver", "saver", BadgeIndianRupee],
  ["balanced", "Balanced", "balanced", ShieldCheck],
  ["treatChoice", "Full Flavor Pick", "treat", CakeSlice],
];

function money(value) {
  return `Rs.${value}`;
}

function itemNames(combo) {
  return combo?.items?.map((item) => item.name).join(" + ") || "No combo found";
}

function ComboCard({ title, combo, tone, Icon }) {
  if (!combo) {
    return (
      <article className="combo-card">
        <p className="combo-label">{title}</p>
        <h3>No combo found</h3>
        <p className="muted">Try a higher budget for this shop.</p>
      </article>
    );
  }

  return (
    <article className={`combo-card ${tone}`}>
      <div className="combo-title-row">
        <p className="combo-label">{title}</p>
        <Icon size={18} />
      </div>
      <h3>{itemNames(combo)}</h3>
      <div className="combo-meta">
        <span>{money(combo.total)}</span>
        <span>{combo.remaining === 0 ? "Full budget" : `${money(combo.remaining)} left`}</span>
        <span className={`health-chip ${tone}`}>{combo.healthLabel || "Choice"}</span>
      </div>
      <div className="items-row">
        {combo.items.map((item) => (
          <span key={`${item.name}-${item.price}`}>
            {item.name} {money(item.price)}
            {item.healthLabel && <small>{item.healthLabel} - {item.healthNote}</small>}
          </span>
        ))}
      </div>
    </article>
  );
}

function ProductDetail({ item }) {
  return (
    <article className="product-card">
      <div>
        <h4>{item.name}</h4>
        <p>{item.details || "Menu item details will be shown here."}</p>
      </div>
      <div className="product-meta">
        <span>{money(item.price)}</span>
        <span>{item.bestFor || "quick choice"}</span>
        {item.healthScore && <span>Health {item.healthScore}/10</span>}
      </div>
      {item.ingredients?.length > 0 && (
        <p className="ingredients">Uses: {item.ingredients.join(", ")}</p>
      )}
      {item.caution && <p className="caution"><Info size={14} /> {item.caution}</p>}
    </article>
  );
}

function App() {
  const [shops, setShops] = useState([]);
  const [selectedShop, setSelectedShop] = useState(null);
  const [selectedBudget, setSelectedBudget] = useState(null);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("loading");
  const [message, setMessage] = useState("");
  const [query, setQuery] = useState("");
  const [activeCategory, setActiveCategory] = useState("all");

  useEffect(() => {
    fetch(`${API_BASE}/api/shops`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend returned an error while loading shops.");
        }
        return response.json();
      })
      .then((data) => {
        setShops(Array.isArray(data) ? data : []);
        setStatus("ready");
        setMessage("");
      })
      .catch(() => {
        setStatus("error");
        setMessage("Backend is not reachable. Start Flask on port 5000.");
      });
  }, []);

  const filteredShops = useMemo(() => {
    const term = query.trim().toLowerCase();

    return shops.filter((shop) => {
      if (activeCategory !== "all" && shop.category !== activeCategory) {
        return false;
      }

      if (!term) return true;

      const text = [
        shop.name,
        shop.category,
        categoryLabels[shop.category],
        shop.area,
        shop.summary,
        ...(shop.popularFor || []),
        ...(shop.menu || []).flatMap((item) => [item.name, item.bestFor, ...(item.tags || [])]),
      ].join(" ").toLowerCase();
      return text.includes(term);
    });
  }, [activeCategory, query, shops]);

  const categoryOptions = useMemo(() => {
    const counts = shops.reduce((acc, shop) => {
      acc[shop.category] = (acc[shop.category] || 0) + 1;
      return acc;
    }, {});

    return [
      ["all", "All", shops.length],
      ...Object.entries(counts).map(([category, count]) => [
        category,
        categoryLabels[category] || category,
        count,
      ]),
    ];
  }, [shops]);

  const totalProducts = useMemo(
    () => shops.reduce((total, shop) => total + (shop.menu?.length || 0), 0),
    [shops]
  );

  const mallShop = useMemo(
    () => shops.find((shop) => shop.category === "mall"),
    [shops]
  );

  const screen = useMemo(() => {
    if (result?.shop) return "results";
    if (selectedShop) return "budget";
    return "shops";
  }, [selectedShop, result]);

  async function pickBudget(budget) {
    setSelectedBudget(budget);
    setStatus("loading-result");
    setMessage("");

    try {
      const response = await fetch(`${API_BASE}/api/recommendations`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ shopId: selectedShop.id, budget }),
      });
      const data = await response.json();

      if (!response.ok || data.error) {
        throw new Error(data.error || "Could not load recommendations.");
      }

      setResult(data);
      setStatus("ready");
    } catch (error) {
      setStatus("ready");
      setMessage(error.message || "Could not load recommendations.");
    }
  }

  function resetToShops() {
    setSelectedShop(null);
    setSelectedBudget(null);
    setResult(null);
    setMessage("");
  }

  return (
    <main className="app-shell">
      <section className="topbar">
        <div>
          <p className="eyebrow"><MapPin size={15} /> Tirunelveli smart shopping advisor</p>
          <h1>Choose smarter across food, malls, and daily buys.</h1>
          <p className="hero-copy">
            Compare shops, mall products, ingredients, budget, taste, value, and health tradeoffs in one flow.
          </p>
          <div className="hero-stats">
            <span><Store size={16} /> {shops.length || "--"} places</span>
            <span><Tags size={16} /> {totalProducts || "--"} products</span>
            <span><ShoppingBag size={16} /> Mall mode</span>
          </div>
        </div>
        {(selectedShop || result) && (
          <button className="icon-button" onClick={resetToShops} aria-label="Back to shops" title="Back to shops">
            <ArrowLeft size={20} />
          </button>
        )}
      </section>

      {screen === "shops" && (
        <section className="content">
          <div className="value-strip">
            <div><Sparkles size={20} /><span>Why AI?</span><p>It compares many combos faster than manual guessing.</p></div>
            <div><Salad size={20} /><span>Health view</span><p>Each choice is marked healthy, moderate, or treat.</p></div>
            <div><ShoppingBag size={20} /><span>Mall products</span><p>Bundle snacks, gifts, gadgets, beauty, and essentials within budget.</p></div>
          </div>

          <div className="section-head shop-head">
            <div>
              <h2>Pick a place</h2>
              <p>More local places, richer products, and item details before the AI suggests.</p>
            </div>
            <label className="search-box">
              <Search size={17} />
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Search snacks, mall, gifts, gadgets..."
              />
            </label>
          </div>

          <div className="filter-row" aria-label="Shop category filters">
            {categoryOptions.map(([category, label, count]) => {
              const Icon = category === "all" ? Store : categoryIcons[category] || Coffee;
              return (
                <button
                  key={category}
                  className={activeCategory === category ? "filter-chip active" : "filter-chip"}
                  onClick={() => setActiveCategory(category)}
                >
                  <Icon size={16} />
                  <span>{label}</span>
                  <small>{count}</small>
                </button>
              );
            })}
          </div>

          {mallShop && (
            <button className="mall-feature" onClick={() => setSelectedShop(mallShop)}>
              <span className="mall-icon"><ShoppingBag size={26} /></span>
              <span>
                <strong>{mallShop.name}</strong>
                <small>{mallShop.menu?.length || 0} products across fashion, gadgets, beauty, cafe, and essentials</small>
              </span>
              <Sparkles size={20} />
            </button>
          )}

          {status === "error" && (
            <div className="notice">{message}</div>
          )}

          <div className="shop-grid">
            {filteredShops.map((shop) => {
              const Icon = categoryIcons[shop.category] || Coffee;
              return (
                <button className="shop-card" key={shop.id} onClick={() => setSelectedShop(shop)}>
                  <span className="category-icon"><Icon size={24} /></span>
                  <span className="shop-name">{shop.name}</span>
                  <span className="shop-summary">{shop.summary}</span>
                  <span className="shop-category">
                    {categoryLabels[shop.category] || shop.category} - {shop.area}
                  </span>
                  <span className="rating-row"><Star size={15} /> {shop.rating || "New"} - {shop.priceBand}</span>
                  <span className="ai-reason">{shop.whyUseAI}</span>
                  <span className={shop.menuAvailable ? "menu-chip live" : "menu-chip"}>
                    {shop.menu?.length || 0} products
                  </span>
                </button>
              );
            })}
          </div>
        </section>
      )}

      {screen === "budget" && selectedShop && (
        <section className="content detail-layout">
          <div className="place-panel">
            <p className="eyebrow"><MapPin size={15} /> {selectedShop.area}</p>
            <h2>{selectedShop.name}</h2>
            <p>{selectedShop.summary}</p>
            <div className="place-stats">
              <span><Star size={15} /> {selectedShop.rating || "New"}</span>
              <span>{selectedShop.priceBand}</span>
              <span>{selectedShop.menu?.length || 0} products</span>
            </div>
            <div className="why-box">
              <Sparkles size={18} />
              <p>{selectedShop.whyUseAI}</p>
            </div>
          </div>

          <div>
            <div className="section-head">
              <h2>Choose budget</h2>
              <p>Higher budgets unlock shareable combos, full meals, and healthier add-ons.</p>
            </div>

            <div className="budget-grid">
              {BUDGETS.map((budget) => (
                <button
                  className="budget-card"
                  key={budget}
                  onClick={() => pickBudget(budget)}
                  disabled={status === "loading-result"}
                >
                  <BadgeIndianRupee size={24} />
                  <span>{money(budget)}</span>
                </button>
              ))}
            </div>

            {status === "loading-result" && <div className="notice">Comparing taste, price, ingredients, and health notes...</div>}
            {message && <div className="notice">{message}</div>}
          </div>

          <section className="menu-preview">
            <h3>Product details</h3>
            <div className="product-grid">
              {selectedShop.menu.map((item) => (
                <ProductDetail key={`${item.name}-${item.price}`} item={item} />
              ))}
            </div>
          </section>
        </section>
      )}

      {screen === "results" && result?.shop && (
        <section className="content results-layout">
          <div className="section-head results-head">
            <div>
              <p className="eyebrow"><Sparkles size={15} /> AI comparison complete</p>
              <h2>{result.shop.name}</h2>
              <p>{categoryLabels[result.shop.category]} choices for {money(selectedBudget)} with product details</p>
            </div>
            <HeartPulse size={30} />
          </div>

          <div className="ai-box">{result.explanation}</div>

          <div className="combo-grid">
            {recommendationCards.map(([key, title, tone, Icon]) => (
              <ComboCard key={key} title={title} combo={result.recommendations[key]} tone={tone} Icon={Icon} />
            ))}
          </div>

          <div className="all-combos">
            <h3>More choices within budget</h3>
            <div className="combo-list">
              {result.allCombinations.slice(0, 80).map((combo, index) => (
                <div className="combo-line" key={`${combo.total}-${index}`}>
                  <span>
                    {itemNames(combo)}
                    {combo.healthLabel && <small>{combo.healthLabel}</small>}
                  </span>
                  <strong>{money(combo.total)}</strong>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}
    </main>
  );
}

export default App;
