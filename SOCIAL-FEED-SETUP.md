# Anega Sarees — automatic social feed

The website reads \`social-feed.json\`. A scheduled GitHub Actions workflow refreshes it about every six hours and can also be started manually from the repository's Actions tab.

## Required repository configuration

Ask the adult who administers the Anega Sarees social accounts to configure these values in the repository's GitHub Actions settings. **Never put access tokens or API keys in website HTML, JavaScript, or committed files.**

Repository secrets:
- \`YOUTUBE_API_KEY\` — a YouTube Data API key with YouTube Data API v3 enabled.
- \`META_PAGE_ACCESS_TOKEN\` — a Page access token for the Facebook Page connected to @anegatex, with the permissions required to read the linked professional Instagram account's media.
- \`META_IG_USER_ID\` — the Instagram professional account ID associated with that Page.

Optional repository variable:
- \`META_GRAPH_API_VERSION\` — Graph API version, for example \`v27.0\`. Keep this current with Meta's supported version.

For Instagram, the Page must be linked to the professional Instagram account and the Meta app/token must have the appropriate approved permissions. The workflow reads the latest Reel from the account's media list. Meta may omit a playable video URL for some Reels; in that case the website links to the Reel instead.

## How it works

- YouTube: resolves the \`@anegasarees\` handle, finds the channel's uploads playlist, and reads its newest upload.
- Instagram: reads recent media for the linked professional account and selects the newest Reel.
- The workflow stores only public post details and public media URLs in \`social-feed.json\`; credentials remain in GitHub Actions secrets.
- If one provider temporarily fails, the last successful item for that provider is retained.
- The popup appears after a short delay and remembers dismissal for seven days on that browser.
- The existing four locally hosted customer/business videos, navigation, visitor counter, WhatsApp links and other sections are left in place.

## Manual refresh

After adding the repository secrets, open **Actions → Refresh Anega Sarees social feed → Run workflow**. The scheduled workflow then refreshes it every six hours.
