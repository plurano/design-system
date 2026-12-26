# Places for the project look

A project look is a kit: the same parts, arranged once for each place where people meet the project. This page lists every place with its exact size, safe area, crop and file limit, and the source of each number.

This page is generated. Change `tools/look/places.toml`, then run `uv run tools/look/frame.py table`.

## Build the pictures

```bash
uv run tools/look/frame.py build tools/look/placeholder.toml /path/to/output
```

The project file holds the name, the tagline, the colours and the art. The command writes one PNG for each place and theme, reads its size and bytes back, and stops at the first broken rule. `sheet.png` shows all of them with the safe area in green, covered parts in red and the crop in blue.

The placeholder art proves the frame only. No picture goes live before a design round is accepted. Run the tests with `uv run tools/look/test_frame.py`.

## Sizes

Boxes are given as width x height at x,y, in pixels from the upper left corner. "None named" means that the source states no limit.

| Place | File | Size | Safe area | Covered | Crop | File limit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GitHub: Organisation picture | `github-avatar.png` | 500x500 | 352x352 at 74,74 | none | circle | 1,000,000 bytes |
| GitHub: Repository social preview | `github-social.png` | 1280x640 | 1120x480 at 80,80 | none | none | 1,000,000 bytes |
| GitHub: README header | `readme-header-light.png`<br>`readme-header-dark.png` | 1660x592 | 1532x464 at 64,64 | none | none | none named |
| Discord: Server icon | `discord-icon.png` | 1024x1024 | 722x722 at 151,151 | none | circle | none named |
| Discord: Invite background | `discord-invite.png` | 1920x1080 | 580x680 at 60,200<br>580x680 at 1280,200 | 560x860 at 680,110 | none | none named |
| Discord: Server banner | `discord-banner.png` | 960x540 | 840x390 at 60,90 | 960x48 at 0,0 | none | none named |
| Web: Open Graph image | `open-graph.png` | 1200x630 | 1050x480 at 75,75 | none | none | 1,000,000 bytes |
| X: Profile picture | `x-avatar.png` | 400x400 | 282x282 at 59,59 | none | circle | 2,000,000 bytes |
| X: Header | `x-header.png` | 1500x500 | 1000x380 at 420,60 | 400x170 at 0,330 | none | 2,000,000 bytes |
| Mastodon: Profile picture | `mastodon-avatar.png` | 400x400 | 282x282 at 59,59 | none | circle | 2,000,000 bytes |
| Mastodon: Header | `mastodon-header.png` | 1500x500 | 1000x380 at 420,60 | 400x170 at 0,330 | none | 2,000,000 bytes |
| Bluesky: Profile picture | `bluesky-avatar.png` | 1000x1000 | 706x706 at 147,147 | none | circle | 1,000,000 bytes |
| Bluesky: Banner | `bluesky-banner.png` | 1500x500 | 1000x380 at 420,60 | 400x170 at 0,330 | none | 1,000,000 bytes |
| Reddit: Community icon | `reddit-icon.png` | 300x300 | 212x212 at 44,44 | none | circle | none named |
| Reddit: Community banner | `reddit-banner.png` | 1080x128 | 760x100 at 160,14 | 150x64 at 0,64 | none | none named |
| LinkedIn: Page logo | `linkedin-logo.png` | 400x400 | 320x320 at 40,40 | none | none | 3,000,000 bytes |
| LinkedIn: Page cover | `linkedin-cover.png` | 1512x256 | 780x200 at 420,28 | 400x166 at 0,90<br>300x80 at 1212,176 | none | 3,000,000 bytes |
| YouTube: Channel banner | `youtube-banner.png` | 2560x1440 | 1542x422 at 509,509 | none | none | 6,000,000 bytes |
| YouTube: Channel picture | `youtube-avatar.png` | 800x800 | 564x564 at 118,118 | none | circle | 15,000,000 bytes |
| YouTube: Video watermark | `youtube-watermark.png` | 150x150 | 130x130 at 10,10 | none | none | 1,000,000 bytes |
| Social feeds: Square post | `post.png` | 1200x1200 | 1000x1000 at 100,100 | none | none | 2,000,000 bytes |
| Web: Favicon | `favicon.png` | 96x96 | 80x80 at 8,8 | none | none | none named |
| Web: Installed app icon | `app-icon.png` | 512x512 | 288x288 at 112,112 | none | maskable | none named |
| Web: Site hero | `site-hero-light.png`<br>`site-hero-dark.png` | 1920x900 | 1680x660 at 120,120 | none | none | 300,000 bytes |

## Sources

"Page" means that the page itself was read. "Index" means that the page refuses automated readers and its text was read through a search index; open those pages by hand before rollout. The last column is what no source states and this repository chose.

| File | Source | Read | Checked | The source says | Chosen here |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `github-avatar` | [GitHub](https://docs.github.com/en/account-and-profile/reference/profile-reference) | page | 2026-12-26 | PNG, JPG or GIF; less than 1 MB; smaller than 3000 by 3000; about 500 by 500 recommended. | The page speaks of profile pictures; the organisation page names no size. The mark stays inside a circle so that it survives round and square display. |
| `github-social` | [GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview) | page | 2026-12-26 | PNG, JPG or GIF under 1 MB; at least 640 by 320, 1280 by 640 for best display; a solid background is the safe choice. | Margin of 80 pixels. |
| `readme-header` | [GitHub](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) | page | 2026-12-26 | The picture element with prefers-color-scheme shows one image in light mode and another in dark mode. | No page names a size: 1660 by 592 is twice the 830 by 296 of the design rounds. Margin of 64 pixels. |
| `discord-icon` | [Discord](https://docs.discord.com/developers/resources/guild) | page | 2026-12-26 | 1024x1024 PNG, JPEG or GIF; animated only with the ANIMATED_ICON feature. | The mark stays inside a circle so that it survives round and square display. |
| `discord-invite` | [Discord](https://support.discord.com/hc/en-us/articles/4415841146391-Server-Invite-Background) | index | 2026-12-26 | 1920x1080, JPG or PNG, not animated; the invite is an upright pop-up in the middle of the window; avoid logos and text; needs boost level 1. | The size of the pop-up (560 by 860) is an estimate; measure it on a live invite before rollout. |
| `discord-banner` | [Discord](https://support.discord.com/hc/en-us/articles/360028716472-Server-Banners) | index | 2026-12-26 | At least 960x540 at 16:9; keep the top 48 pixels simple for the server title; avoid logos and text. | The name is still in the picture although Discord advises against text; the design round decides. |
| `open-graph` | [Web](https://developers.facebook.com/docs/sharing/webmasters/images/) | page | 2026-12-26 | At least 1200 x 630 for high resolution, close to 1.91:1, at most 8 MB. The protocol itself (https://ogp.me/) names no size and asks for og:image:alt. | Limit of 1 MB instead of 8 MB, because a Bluesky link card takes at most 1,000,000 bytes. |
| `x-avatar` | [X](https://help.x.com/en/managing-your-account/common-issues-when-uploading-profile-photo) | index | 2026-12-26 | 400x400; JPG, GIF or PNG, not animated; at most 2 MB. | The mark stays inside a circle so that it survives round and square display. |
| `x-header` | [X](https://help.x.com/en/managing-your-account/common-issues-when-uploading-profile-photo) | index | 2026-12-26 | 1500x500; 60 pixels at the top and at the bottom can be cropped. | No limit is named for headers; the 2 MB of the profile picture is used. The covered corner is an estimate of where the profile picture sits; measure it before rollout. |
| `mastodon-avatar` | [Mastodon](https://docs.joinmastodon.org/user/profile/) | page | 2026-12-26 | WEBP, PNG, GIF or JPG up to 2 MB; downscaled to 400x400. | The server code on the main branch allows 8 MB; the lower, documented limit is used. The mark stays inside a circle so that it survives round and square display. |
| `mastodon-header` | [Mastodon](https://docs.joinmastodon.org/user/profile/) | page | 2026-12-26 | WEBP, PNG, GIF or JPG up to 2 MB; downscaled to 1500x500. | The covered corner is an estimate of where the profile picture sits; measure it before rollout. |
| `bluesky-avatar` | [Bluesky](https://github.com/bluesky-social/atproto/blob/main/packages/api/lexicons/app/bsky/actor/profile.json) | page | 2026-12-26 | PNG or JPEG, at most 1,000,000 bytes; no size in pixels. | Size of 1000 by 1000. The mark stays inside a circle so that it survives round and square display. |
| `bluesky-banner` | [Bluesky](https://github.com/bluesky-social/social-app/blob/main/src/view/com/util/UserBanner.tsx) | page | 2026-12-26 | The app crops banners to 3:1 and compresses them to at most 2000 pixels and 1,000,000 bytes. | 1500 by 500, the same picture as on X and Mastodon. The covered corner is an estimate of where the profile picture sits; measure it before rollout. |
| `reddit-icon` | [Reddit](https://support.reddithelp.com/hc/en-us/articles/15484265952660-Community-icon) | index | 2026-12-26 | 300x300. | An older moderator page says 256x256. The mark stays inside a circle so that it survives round and square display. |
| `reddit-banner` | [Reddit](https://support.reddithelp.com/hc/en-us/articles/15484339588884-Banner) | index | 2026-12-26 | 1080 x 128 recommended, at least 1072 x 128 on desktop. | An older moderator page asks for a width of 4000 pixels, and for 1600 by 480 on phones. The covered corner is an estimate of where the icon sits; measure it before rollout. |
| `linkedin-logo` | [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a563309/image-specifications-for-your-linkedin-pages-and-career-pages) | page | 2026-12-26 | 400 x 400 recommended, at least 268 x 268; PNG or JPEG, at most 3 MB; shown on light and dark backgrounds. | Margin of 40 pixels. |
| `linkedin-cover` | [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a563309/image-specifications-for-your-linkedin-pages-and-career-pages) | page | 2026-12-26 | 1512 x 256; PNG or JPEG, at most 3 MB; edges can be trimmed, so keep details away from them and above all from the lower right corner. | A search index still shows 1128 x 191 and 4200 x 700 for this help article; the live page counts. The sizes of both covered corners are estimates; measure them before rollout. |
| `youtube-banner` | [YouTube](https://support.google.com/youtube/answer/10456525?hl=en) | page | 2026-12-26 | 2560 x 1440 recommended, at least 2048 x 1152; at most 6 MB; safe area of 1235 x 338 at the smallest size. | The safe area is scaled by 1.25 and taken as centred; the page does not state its position. |
| `youtube-avatar` | [YouTube](https://support.google.com/youtube/answer/10456525?hl=en) | page | 2026-12-26 | Shown at 98 x 98; at most 15 MB. | Size of 800 by 800. The mark stays inside a circle so that it survives round and square display. |
| `youtube-watermark` | [YouTube](https://support.google.com/youtube/answer/10456525?hl=en) | page | 2026-12-26 | Square, at least 150 x 150, less than 1 MB. | Margin of 10 pixels. |
| `post` | [Social feeds](https://github.com/bluesky-social/social-app/blob/main/src/lib/constants.ts) | page | 2026-12-26 | Bluesky takes at most 4000 pixels and 2,000,000 bytes per picture; Mastodon allows 16 MB (https://docs.joinmastodon.org/user/posting/). | One square file under the stricter of the two limits. Margin of 100 pixels. |
| `favicon` | [Web](https://developers.google.com/search/docs/appearance/favicon-in-search) | page | 2026-12-26 | Square, larger than 48x48 recommended; PNG is among the formats. | Size of 96 by 96, margin of 8 pixels. |
| `app-icon` | [Web](https://www.w3.org/TR/appmanifest/) | page | 2026-12-26 | A maskable icon keeps a circle with a radius of 40 percent of its size visible. | Size of 512 by 512. |
| `site-hero` | [Web](https://web.dev/articles/lcp) | page | 2026-12-26 | The largest part of a page should show within 2.5 seconds; no size in pixels. | Size, margin and the limit of 300,000 bytes. |
