import { MVP_ITEM_SLOTS } from "@poe2craftsim/engine";

export function App() {
  return (
    <main className="mx-auto max-w-4xl px-6 py-16">
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-8 shadow-xl">
        <p className="text-xs font-semibold uppercase tracking-widest text-amber-400">
          Phase 0 Scaffold Ready
        </p>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-50">
          poe2craftsim
        </h1>
        <p className="mt-3 max-w-2xl text-sm text-zinc-400">
          Web-based Path of Exile 2 (1.0) crafting simulator, exact odds
          calculator, step-by-step guide, and unwanted-mod recovery advisor.
        </p>

        <section className="mt-8">
          <h2 className="text-sm font-medium text-zinc-300">
            Initial MVP Item Slots
          </h2>
          <ul className="mt-3 flex flex-wrap gap-2">
            {MVP_ITEM_SLOTS.map((slot) => (
              <li
                key={slot.id}
                className="rounded-md border border-zinc-700 bg-zinc-800/80 px-3 py-1.5 text-xs font-medium text-zinc-200"
              >
                {slot.label}
              </li>
            ))}
          </ul>
        </section>
      </div>
    </main>
  );
}
