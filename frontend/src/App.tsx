import { lazy, Suspense } from "react";
import { BrowserRouter, NavLink, Route, Routes } from "react-router-dom";
const pages = { Dashboard: lazy(() => import("./pages/Dashboard")), Repository: lazy(() => import("./pages/Repository")),
  Analysis: lazy(() => import("./pages/Analysis")), Amendments: lazy(() => import("./pages/Amendments")) };
const nav: [string, string, keyof typeof pages][] = [["/", "Dashboard", "Dashboard"], ["/repository", "Legal repository", "Repository"],
  ["/analysis", "Analysis & conflicts", "Analysis"], ["/amendments", "Amendments", "Amendments"]];
export default function App() {
  return <BrowserRouter><a className="skip" href="#main">Skip to content</a>
    <header><nav aria-label="Primary">{nav.map(([to, label]) => <NavLink key={to} to={to} end>{label}</NavLink>)}</nav></header>
    <main id="main"><Suspense fallback={<p role="status">Loading page…</p>}><Routes>
      {nav.map(([to, , k]) => { const P = pages[k]; return <Route key={to} path={to} element={<P />} />; })}</Routes></Suspense></main></BrowserRouter>;
}
