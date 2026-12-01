// Root route: document shell and global head. beforeLoad reads the WorkOS session server-side,
// hands the access token to Convex's SSR HTTP client, and puts userId/token in route context.
import {
  HeadContent,
  Outlet,
  Scripts,
  createRootRouteWithContext,
} from "@tanstack/react-router";
import { createServerFn } from "@tanstack/react-start";
import { getAuth } from "@workos/authkit-tanstack-react-start";
import appCssUrl from "../app.css?url";
import { useEffect } from "react";
import { ensureBotId } from "@/lib/booking/botid-client";
import { NotFoundPage } from "@/components/status-pages";
import type { QueryClient } from "@tanstack/react-query";
import type { ReactNode } from "react";
import type { ConvexReactClient } from "convex/react";
import type { ConvexQueryClient } from "@convex-dev/react-query";

const fetchWorkosAuth = createServerFn({ method: "GET" }).handler(async () => {
  const auth = await getAuth();

  return {
    userId: auth.user?.id ?? null,
    token: auth.user ? auth.accessToken : null,
  };
});

export const Route = createRootRouteWithContext<{
  queryClient: QueryClient;
  convexClient: ConvexReactClient;
  convexQueryClient: ConvexQueryClient;
}>()({
  head: () => ({
    meta: [
      {
        charSet: "utf-8",
      },
      {
        name: "viewport",
        content: "width=device-width, initial-scale=1",
      },
      {
        title: "Alignment Hive",
      },
    ],
    links: [
      { rel: "stylesheet", href: appCssUrl },
      // svg for browsers that render it; png/ico fallback for Safari (which
      // does not reliably render svg favicons). The 16px png is hand-tuned.
      { rel: "icon", href: "/favicon.svg", type: "image/svg+xml" },
      { rel: "icon", href: "/favicon-32.png", type: "image/png", sizes: "32x32" },
      { rel: "icon", href: "/favicon-16.png", type: "image/png", sizes: "16x16" },
    ],
  }),
  // The document lives in shellComponent, not component, so it also wraps the
  // error and not-found pages when the root route itself fails (e.g. beforeLoad
  // throws): without it those render with no <head>, so no CSS and no hydration.
  shellComponent: RootDocument,
  component: RootComponent,
  notFoundComponent: NotFoundPage,
  beforeLoad: async (ctx) => {
    const { userId, token } = await fetchWorkosAuth();

    if (token) {
      ctx.context.convexQueryClient.serverHttpClient?.setAuth(token);
    }

    return { userId, token };
  },
});

function RootComponent() {
  // Kick off Vercel BotID early so its fetch patch is in place for the protected booking
  // endpoints. Booking fetches also await ensureBotId() so a direct page load can't race it.
  useEffect(() => {
    void ensureBotId();
  }, []);

  return <Outlet />;
}

function RootDocument({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en">
      <head>
        <HeadContent />
      </head>
      <body>
        {children}
        <Scripts />
      </body>
    </html>
  );
}
