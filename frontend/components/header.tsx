"use client";
import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { ArrowUpRight, ShieldCheck } from "lucide-react";
import { Button } from "./ui/button";
export function Header() {
  const path = usePathname();
  return (
    <header className="topbar">
      <div className="wrap">
        <Link href="/" className="brand">
          <Image src="/icon.svg" alt="" width={33} height={33} unoptimized />
          BriefReady
        </Link>
        <nav aria-label="Main">
          {[
            ["/", "Overview"],
            ["/workspace", "Workspace"],
            ["/evaluation", "Evaluation"],
          ].map(([href, label]) => (
            <Link
              key={href}
              href={href}
              aria-current={path === href ? "page" : undefined}
            >
              {label}
            </Link>
          ))}
        </nav>
        {path === "/workspace" ? (
          <span className="flex gap-2 items-center text-sm text-muted-foreground">
            <ShieldCheck size={17} />
            No saved sessions
          </span>
        ) : (
          <Button asChild>
            <Link href="/workspace">
              Open workspace <ArrowUpRight />
            </Link>
          </Button>
        )}
      </div>
    </header>
  );
}
