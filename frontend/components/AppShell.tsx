// App shell with navigation and tenant selector
'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { TenantSelector } from './TenantSelector';
import { ThemeToggle } from './ThemeToggle';
import { LogoMark } from './LogoMark';

const navItems = [
  { href: '/', label: 'Dashboard' },
  { href: '/datasets', label: 'Datasets' },
  { href: '/training', label: 'Training' },
  { href: '/experiments', label: 'Experiments' },
  { href: '/models', label: 'Models' },
  { href: '/serve', label: 'Serve' },
  { href: '/monitoring', label: 'Monitoring' },
  { href: '/admin', label: 'Admin' },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen">
      <header className="border-b border-[color:var(--nav-border)] bg-[var(--nav-bg)] shadow-[0_10px_40px_-30px_rgba(15,23,42,0.9)] backdrop-blur">
        <div className="shell-container flex w-full flex-col gap-3 py-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-center gap-6">
            <Link href="/" className="text-xl font-semibold text-[color:var(--nav-text)]">
              <span className="flex items-center gap-3">
                <LogoMark />
                <span>DrMLlm</span>
              </span>
            </Link>
            <nav className="hidden flex-wrap items-center gap-2 text-sm lg:flex">
              {navItems.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`rounded-md px-3 py-1.5 ${
                    pathname === item.href
                      ? 'bg-[color:var(--nav-active-bg)] text-[color:var(--nav-active-text)] shadow-[var(--nav-active-shadow)]'
                      : 'text-[color:var(--nav-link)] hover:bg-[color:var(--nav-link-hover-bg)]'
                  }`}
                >
                  {item.label}
                </Link>
              ))}
            </nav>
          </div>
          <div className="flex items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2 text-sm lg:hidden">
              {navItems.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`rounded-md px-2 py-1 ${
                    pathname === item.href
                      ? 'bg-[color:var(--nav-active-bg)] text-[color:var(--nav-active-text)] shadow-[var(--nav-active-shadow)]'
                      : 'text-[color:var(--nav-link)] hover:bg-[color:var(--nav-link-hover-bg)]'
                  }`}
                >
                  {item.label}
                </Link>
              ))}
            </div>
            <div className="flex items-center gap-3">
              <ThemeToggle />
              <TenantSelector />
            </div>
          </div>
        </div>
      </header>
      <main className="shell-container py-8">{children}</main>
    </div>
  );
}
