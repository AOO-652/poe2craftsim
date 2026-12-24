import type { DataManifest, ItemClassShard, ItemClassSummary } from "@poe2craftsim/engine";
import { useEffect, useMemo, useState } from "react";

function formatKiB(bytes: number): string {
  return `${(bytes / 1024).toFixed(1)} KiB`;
}

export function App() {
  const [manifest, setManifest] = useState<DataManifest | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedSlug, setSelectedSlug] = useState<string>("boots");
  const [shard, setShard] = useState<ItemClassShard | null>(null);
  const [search, setSearch] = useState("");

  useEffect(() => {
    let active = true;
    fetch("/data/manifest.json")
      .then((res) => {
        if (!res.ok) throw new Error(`Failed to load manifest (${res.status})`);
        return res.json() as Promise<DataManifest>;
      })
      .then((data) => {
        if (active) setManifest(data);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : String(err));
      });
    return () => {
      active = false;
    };
  }, []);

  const selectedSummary: ItemClassSummary | undefined = useMemo(
    () => manifest?.classes.find((c) => c.slug === selectedSlug),
    [manifest, selectedSlug],
  );

  useEffect(() => {
    if (!selectedSummary) return;
    let active = true;
    setShard(null);
    fetch(`/data/${selectedSummary.file}`)
      .then((res) => {
        if (!res.ok) throw new Error(`Failed to load ${selectedSummary.file}`);
        return res.json() as Promise<ItemClassShard>;
      })
      .then((data) => {
        if (active) setShard(data);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : String(err));
      });
    return () => {
      active = false;
    };
  }, [selectedSummary]);

  const filteredByCategory = useMemo(() => {
    if (!manifest) return [];
    const q = search.trim().toLowerCase();
    return manifest.categories
      .map((category) => ({
        category,
        items: manifest.classes.filter(
          (c) =>
            c.category === category &&
            (!q || c.label.toLowerCase().includes(q) || c.category.toLowerCase().includes(q)),
        ),
      }))
      .filter((group) => group.items.length > 0);
  }, [manifest, search]);

  return (
    <main className="mx-auto max-w-7xl px-6 py-10">
      <header className="flex flex-col gap-4 border-b border-zinc-800 pb-6 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-amber-400">
            Phase 1 Data Foundation
          </p>
          <h1 className="mt-1 text-3xl font-bold tracking-tight text-zinc-50">poe2craftsim</h1>
          <p className="mt-2 max-w-2xl text-sm text-zinc-400">
            Offline-compiled Path of Exile 2 item &amp; modifier shards ready for the crafting
            simulator and unwanted-mod recovery engine.
          </p>
        </div>
        {manifest && (
          <dl className="grid grid-cols-2 gap-x-6 gap-y-2 rounded-lg border border-zinc-800 bg-zinc-900/70 px-4 py-3 text-xs sm:grid-cols-4">
            <div>
              <dt className="text-zinc-500">Patch</dt>
              <dd className="font-mono font-semibold text-zinc-100">{manifest.patch}</dd>
            </div>
            <div>
              <dt className="text-zinc-500">Item Classes</dt>
              <dd className="font-mono font-semibold text-zinc-100">{manifest.totals.classCount}</dd>
            </div>
            <div>
              <dt className="text-zinc-500">Bases</dt>
              <dd className="font-mono font-semibold text-zinc-100">{manifest.totals.baseCount}</dd>
            </div>
            <div>
              <dt className="text-zinc-500">Total Gzip</dt>
              <dd className="font-mono font-semibold text-amber-300">
                {formatKiB(manifest.totals.totalShardsGzipBytes)}
              </dd>
            </div>
          </dl>
        )}
      </header>

      {error && (
        <div className="mt-6 rounded-lg border border-red-900/80 bg-red-950/50 p-4 text-sm text-red-200">
          {error}
        </div>
      )}

      {manifest && (
        <div className="mt-6 grid gap-6 lg:grid-cols-[320px_1fr]">
          <aside className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4">
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filter item classes..."
              className="w-full rounded-md border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm text-zinc-100 placeholder:text-zinc-500 focus:border-amber-500 focus:outline-none"
            />
            <div className="mt-4 max-h-[65vh] space-y-4 overflow-y-auto pr-1">
              {filteredByCategory.map((group) => (
                <div key={group.category}>
                  <h2 className="text-[11px] font-semibold uppercase tracking-wider text-zinc-500">
                    {group.category}
                  </h2>
                  <ul className="mt-1.5 space-y-1">
                    {group.items.map((item) => {
                      const active = item.slug === selectedSlug;
                      return (
                        <li key={item.slug}>
                          <button
                            type="button"
                            onClick={() => setSelectedSlug(item.slug)}
                            className={`flex w-full items-center justify-between rounded-md px-2.5 py-1.5 text-left text-xs transition ${
                              active
                                ? "bg-amber-500/15 font-semibold text-amber-300 ring-1 ring-amber-500/40"
                                : "text-zinc-300 hover:bg-zinc-800/80"
                            }`}
                          >
                            <span>{item.label}</span>
                            <span className="font-mono text-[11px] text-zinc-500">
                              {item.baseCount}
                            </span>
                          </button>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              ))}
            </div>
          </aside>

          <section className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-6">
            {selectedSummary && (
              <>
                <div className="flex flex-wrap items-baseline justify-between gap-2 border-b border-zinc-800 pb-4">
                  <div>
                    <p className="text-xs text-zinc-500">{selectedSummary.category}</p>
                    <h2 className="text-2xl font-bold text-zinc-100">{selectedSummary.label}</h2>
                  </div>
                  <div className="flex flex-wrap gap-2 text-xs font-mono">
                    <span className="rounded bg-zinc-800 px-2 py-1 text-zinc-300">
                      {selectedSummary.baseCount} bases
                    </span>
                    <span className="rounded bg-zinc-800 px-2 py-1 text-sky-300">
                      {selectedSummary.prefixFamilyCount}P / {selectedSummary.suffixFamilyCount}S
                      families
                    </span>
                    <span className="rounded bg-zinc-800 px-2 py-1 text-purple-300">
                      {selectedSummary.desecratedModCount} desecrated
                    </span>
                    <span className="rounded bg-zinc-800 px-2 py-1 text-amber-300">
                      {formatKiB(selectedSummary.gzipBytes)} gz
                    </span>
                  </div>
                </div>

                {selectedSummary.weightCoverage.missing > 0 && (
                  <p className="mt-4 rounded-md border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-200">
                    Weight overlay status: {selectedSummary.weightCoverage.verified} verified /{" "}
                    {selectedSummary.weightCoverage.missing} uniform fallback (GGG removed spawn
                    weights from game files — community overlay pending).
                  </p>
                )}

                {!shard ? (
                  <p className="mt-6 text-sm text-zinc-500">Loading {selectedSummary.file}…</p>
                ) : (
                  <div className="mt-6 grid gap-6 xl:grid-cols-2">
                    <div>
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
                        Base Items ({shard.bases.length})
                      </h3>
                      <ul className="mt-2 max-h-80 space-y-1 overflow-y-auto pr-1 text-xs">
                        {shard.bases.map((b) => (
                          <li
                            key={b.id}
                            className="flex items-center justify-between rounded border border-zinc-800/80 bg-zinc-950/60 px-3 py-1.5"
                          >
                            <span className="text-zinc-200">{b.name}</span>
                            <span className="font-mono text-zinc-500">iLvl {b.dropLevel}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
                        Modifier Families ({Object.keys(shard.families).length})
                      </h3>
                      <ul className="mt-2 max-h-80 space-y-1 overflow-y-auto pr-1 text-xs">
                        {Object.values(shard.families)
                          .sort((a, b) => a.affixType.localeCompare(b.affixType) || a.id.localeCompare(b.id))
                          .map((fam) => (
                            <li
                              key={fam.key}
                              className="rounded border border-zinc-800/80 bg-zinc-950/60 px-3 py-1.5"
                            >
                              <div className="flex items-center justify-between gap-2">
                                <span
                                  className={
                                    fam.affixType === "prefix"
                                      ? "font-medium text-sky-300"
                                      : "font-medium text-emerald-300"
                                  }
                                >
                                  {fam.affixType === "prefix" ? "P" : "S"} · {fam.id}
                                </span>
                                <span className="text-[10px] text-zinc-500">
                                  {fam.tags.slice(0, 3).join(", ")}
                                </span>
                              </div>
                              <p className="mt-0.5 truncate text-zinc-400">{fam.topStatText}</p>
                            </li>
                          ))}
                      </ul>
                    </div>
                  </div>
                )}
              </>
            )}
          </section>
        </div>
      )}
    </main>
  );
}
