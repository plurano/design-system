# Picture sizes

A picture kit is one small world for a project, arranged anew for each place where people meet it. The projects drawn so far are the files in `tools/look/projects/`. This page lists every place with its exact size, safe area, crop and file limit, and the source of each number.

This page is generated. Change `tools/look/places.toml`, then run `uv run tools/look/kit.py table`.

## Build the pictures

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and `rsvg-convert` from [librsvg](https://gitlab.gnome.org/GNOME/librsvg).

```bash
uv run tools/look/kit.py build pictures vmafx
```

Leave out the project name to build all projects. For each project you get:

- one SVG and one PNG file for each shape, and the signs in `mark/`
- `guides/`: each place with the safe area in green, covered parts in red and the crop in blue
- `sheet.png`: the pictures in drawn pages, at exact size or at a whole fraction of it

The command stops when a picture has the wrong size, a file is too large, a name or a sign leaves the safe area, something as dark as the text stands under it, or the old side of a picture uses a colour that its machine did not have. A test refuses a kit whose far background rises behind the name or the tagline on the old side. Kits that still wait for this repair stand in `FAR_TO_REPAIR` in `tools/look/test_kit.py`, each with a limit and all with a last day; `tornus` stands before a wall on purpose. `make test` runs the quick tests, and `make test-pictures` runs all of them in one to four minutes.

## Licence of the pictures

The pictures that `tools/look` renders are under the EUPL-1.2, like the code, the drawings of the signs included. A repository that ships them names Lineamentum and this licence beside them. Article 5 of the [licence](https://github.com/plurano/lineamentum/blob/main/LICENSE) says what else you must do when you share or change a picture. The names and marks themselves are excluded: article 5 gives no right to use them, except to say where a work comes from.

## Share pictures for GitHub

GitHub takes the share picture of a repository on its settings page only. After a build, `uv run tools/look/kit.py share pictures` writes `pictures/share.md` with the repository, file and SHA-256 of each picture. `uv run tools/look/kit.py share-check pictures` reads the list back against the files and stops at a missing, changed or extra row. The hashes belong to one build on one machine, so the list is not kept in the repository. The tests ask GitHub for every repository name, so they need a connection.

Give both commands the same projects after the folder. Use `PROJECT` for a built picture or `PROJECT=SHA256:PATH` for a picture the project supplies. Give the SHA-256 as 64 lower-case hex digits. The kit checks the PNG, JPEG or GIF in place and lists its full path. It takes one still picture, RGB or greyscale, with 8 bits a channel. A path may contain `:` and `=`, but no vertical bar or line break.

With no names, both commands leave out projects that have replaced the kit's picture and say why. Today that is SnatchArr. With names, the list holds only the projects you name. So `uv run tools/look/kit.py share pictures SnatchArr=SHA256:PATH` writes a list with SnatchArr alone; for a longer list, name the other projects too. The kit refuses the old crane, also as a copy in another format or cut down to four colours.

## Add a project

A project is one file in `tools/look/projects/` and its pixel art in `tools/look/sprites/<project>/`, written as rows of letters. Start with a copy of `projects/goenvoy.py`.

## Sizes

Boxes are given as width x height at x,y, in pixels from the upper left corner. "None named" means that the source states no limit. "The circle" means that the sign keeps inside the round crop: above the ground, no cell of its 32 x 32 grid lies more than half outside. The ground, the lowest nine rows, runs to the edge and is cut.

| Place | File | Size | Safe area | Covered | Crop | File limit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GitHub: Organisation picture | `mark/github-500.png` | 500x500 | the circle | none | circle | 1,000,000 bytes |
| GitHub: Repository social preview | `github-social.png` | 1280x640 | 1200x560 at 40,40 | none | none | 1,000,000 bytes |
| GitHub: README header | `readme.png` | 830x296 | 790x256 at 20,20 | none | none | none named |
| Discord: Server icon | `mark/discord-1024.png` | 1024x1024 | the circle | none | circle | none named |
| Discord: Invite background | `discord-invite.png` | 1920x1080 | 580x680 at 60,200<br>580x680 at 1280,200 | 560x860 at 680,110 | none | none named |
| Discord: Server banner | `discord-banner.png` | 960x540 | 900x390 at 30,90 | 960x48 at 0,0 | none | none named |
| Web: Open Graph image | `link-preview.png` | 1200x630 | 1120x550 at 40,40 | none | none | 1,000,000 bytes |
| X: Profile picture | `mark/linkedin-mastodon-x-400.png` | 400x400 | the circle | none | circle | 2,000,000 bytes |
| X: Header | `cover.png` | 1500x500 | 1000x380 at 420,60 | 400x170 at 0,330 | none | 2,000,000 bytes |
| Mastodon: Profile picture | `mark/linkedin-mastodon-x-400.png` | 400x400 | the circle | none | circle | 2,000,000 bytes |
| Mastodon: Header | `cover.png` | 1500x500 | 1000x380 at 420,60 | 400x170 at 0,330 | none | 2,000,000 bytes |
| Bluesky: Profile picture | `mark/docker-hub-1000.png` | 1000x1000 | the circle | none | circle | 1,000,000 bytes |
| Bluesky: Banner | `cover.png` | 1500x500 | 1000x380 at 420,60 | 400x170 at 0,330 | none | 1,000,000 bytes |
| Reddit: Community icon | `mark/reddit-300.png` | 300x300 | the circle | none | circle | none named |
| Reddit: Community banner | `reddit-banner.png` | 1080x128 | 760x100 at 160,14 | 150x64 at 0,64 | none | none named |
| LinkedIn: Page logo | `mark/linkedin-mastodon-x-400.png` | 400x400 | 384x384 at 8,8 | none | none | 3,000,000 bytes |
| LinkedIn: Page cover | `linkedin-cover.png` | 1512x256 | 800x224 at 400,16 | 400x166 at 0,90<br>300x80 at 1212,176 | none | 3,000,000 bytes |
| YouTube: Channel banner | `youtube-banner.png` | 2560x1440 | 1542x422 at 509,509 | none | none | 6,000,000 bytes |
| YouTube: Channel picture | `mark/youtube-800.png` | 800x800 | the circle | none | circle | 15,000,000 bytes |
| YouTube: Video watermark | `mark/youtube-watermark-150.png` | 150x150 | 128x128 at 11,11 | none | none | 1,000,000 bytes |
| Social feeds: Square post | `post-square.png` | 1080x1080 | 1000x1000 at 40,40 | none | none | 2,000,000 bytes |
| Web: Favicon | `mark/favicon-96.png` | 96x96 | 96x96 at 0,0 | none | none | none named |
| Web: Installed app icon | `mark/app-icon-512.png` | 512x512 | 288x288 at 112,112 | none | maskable | none named |
| Web: Site hero | `site-hero.png` | 1440x560 | 1360x480 at 40,40 | none | none | 300,000 bytes |
| GitHub: README header on a phone | `readme-phone.png` | 360x148 | 344x132 at 8,8 | none | none | none named |
| LinkedIn: Link post | `linkedin-post.png` | 1200x627 | 1120x547 at 40,40 | none | none | none named |
| Social feeds: Tall post | `post-tall.png` | 1080x1350 | 1000x1080 at 40,135 | none | none | 2,000,000 bytes |
| Instagram and Facebook: Story | `story.png` | 1080x1920 | 952x979 at 64,269 | 1080x269 at 0,0<br>1080x672 at 0,1248 | none | none named |
| Talks and videos: Title slide | `slide.png` | 1920x1080 | 1800x960 at 60,60 | none | none | none named |
| Docker Hub: Organisation picture | `mark/docker-hub-1000.png` | 1000x1000 | 992x992 at 4,4 | none | none | 5,000,000 bytes |
| Discord: Emoji | `mark/128.png` | 128x128 | 128x128 at 0,0 | none | none | 256,000 bytes |

## Sources

"Page" means that the page itself was read. "Index" means that the page refuses automated readers and its text was read through a search index; open those pages by hand before an upload. "None" means that no official source was found. The last column is what no source states and this repository chose.

| Place | Source | Read | Checked | The source says | Chosen here |
| :--- | :--- | :--- | :--- | :--- | :--- |
| GitHub: Organisation picture | [GitHub](https://docs.github.com/en/account-and-profile/reference/profile-reference) | page | 2026-12-26 | PNG, JPG or GIF; less than 1 MB; smaller than 3000 by 3000; about 500 by 500 recommended. | The page speaks of profile pictures; the organisation page names no size. The mark stays inside a circle so that it survives round and square display. |
| GitHub: Repository social preview | [GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview) | page | 2026-12-26 | PNG, JPG or GIF under 1 MB; at least 640 by 320, 1280 by 640 for best display; a solid background is the safe choice. | Margin of 40 pixels. |
| GitHub: README header | [GitHub](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) | page | 2026-12-26 | The picture element with prefers-color-scheme shows one image in light mode and another in dark mode. | No page names a size: 830 pixels is the width of the README column. Margin of 20 pixels. The same picture is used in light and in dark mode. |
| Discord: Server icon | [Discord](https://docs.discord.com/developers/resources/guild) | page | 2026-12-26 | 1024x1024 PNG, JPEG or GIF; animated only with the ANIMATED_ICON feature. | The mark stays inside a circle so that it survives round and square display. |
| Discord: Invite background | [Discord](https://support.discord.com/hc/en-us/articles/4415841146391-Server-Invite-Background) | page | 2026-12-26 | 1920x1080, JPG or PNG, not animated; the invite is an upright pop-up in the middle of the window; avoid logos and text; needs boost level 1. | The size of the pop-up (560 by 860) is an estimate; measure it on a live invite before rollout. |
| Discord: Server banner | [Discord](https://support.discord.com/hc/en-us/articles/360028716472-Server-Banners) | page | 2026-12-26 | At least 960x540 and 16:9; 1920x1080 is resized automatically; keep the top 48 pixels simple; avoid logos and text; needs boost level 2. | The name is in the picture although Discord advises against text. Margin of 30 pixels. |
| Web: Open Graph image | [Web](https://developers.facebook.com/docs/sharing/webmasters/images/) | page | 2026-12-26 | At least 1200 x 630 for high resolution, close to 1.91:1, at most 8 MB. The protocol itself (https://ogp.me/) names no size and asks for og:image:alt. | Limit of 1 MB instead of 8 MB, because a Bluesky link card takes at most 1,000,000 bytes. |
| X: Profile picture | [X](https://help.x.com/en/managing-your-account/common-issues-when-uploading-profile-photo) | page | 2026-12-26 | 400x400; JPG, GIF or PNG; at most 2 MB. | The mark stays inside a circle so that it survives round and square display. |
| X: Header | [X](https://help.x.com/en/managing-your-account/common-issues-when-uploading-profile-photo) | page | 2026-12-26 | 1500x500; 60 pixels at the top and at the bottom can be cropped. | No limit is named for headers; the 2 MB of the profile picture is used. The covered corner is an estimate of where the profile picture sits; measure it before rollout. |
| Mastodon: Profile picture | [Mastodon](https://docs.joinmastodon.org/user/profile/) | page | 2026-12-26 | WEBP, PNG, GIF or JPG up to 2 MB; downscaled to 400x400. | The server code on the main branch allows 8 MB; the lower, documented limit is used. The mark stays inside a circle so that it survives round and square display. |
| Mastodon: Header | [Mastodon](https://docs.joinmastodon.org/user/profile/) | page | 2026-12-26 | WEBP, PNG, GIF or JPG up to 2 MB; downscaled to 1500x500. | The covered corner is an estimate of where the profile picture sits; measure it before rollout. |
| Bluesky: Profile picture | [Bluesky](https://github.com/bluesky-social/atproto/blob/main/packages/api/lexicons/app/bsky/actor/profile.json) | page | 2026-12-26 | PNG or JPEG, at most 1,000,000 bytes; no size in pixels. | Size of 1000 by 1000, the same file as for Docker Hub. The mark stays inside a circle so that it survives round and square display. |
| Bluesky: Banner | [Bluesky](https://github.com/bluesky-social/social-app/blob/main/src/view/com/util/UserBanner.tsx) | page | 2026-12-26 | The app crops banners to 3:1 and compresses them to at most 2000 pixels and 1,000,000 bytes. | 1500 by 500, the same picture as on X and Mastodon. The covered corner is an estimate of where the profile picture sits; measure it before rollout. |
| Reddit: Community icon | [Reddit](https://support.reddithelp.com/hc/en-us/articles/15484265952660-Community-icon) | page | 2026-12-26 | 300x300. | An older moderator page says 256x256. The mark stays inside a circle so that it survives round and square display. |
| Reddit: Community banner | [Reddit](https://support.reddithelp.com/hc/en-us/articles/15484339588884-Banner) | page | 2026-12-26 | At least 1072x128 on desktop and at least 1080x128 on mobile. | An older moderator page asks for a width of 4000 pixels, and for 1600 by 480 on phones. The covered corner is an estimate of where the icon sits; measure it before rollout. |
| LinkedIn: Page logo | [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a563309/image-specifications-for-your-linkedin-pages-and-career-pages) | page | 2026-12-26 | 400 x 400 recommended, at least 268 x 268; PNG or JPEG, at most 3 MB; shown on light and dark backgrounds. | Margin of 8 pixels. |
| LinkedIn: Page cover | [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a563309/image-specifications-for-your-linkedin-pages-and-career-pages) | page | 2026-12-26 | 1512 x 256; PNG or JPEG, at most 3 MB; edges can be trimmed, so keep details away from them and above all from the lower right corner. | A search index still shows 1128 x 191 and 4200 x 700 for this help article; the live page counts. The sizes of both covered corners are estimates; measure them before rollout. |
| YouTube: Channel banner | [YouTube](https://support.google.com/youtube/answer/10456525?hl=en) | page | 2026-12-26 | 2560 x 1440 recommended, at least 2048 x 1152; at most 6 MB; safe area of 1235 x 338 at the smallest size. | The safe area is scaled by 1.25 and taken as centred; the page does not state its position. |
| YouTube: Channel picture | [YouTube](https://support.google.com/youtube/answer/10456525?hl=en) | page | 2026-12-26 | Shown at 98 x 98; at most 15 MB. | Size of 800 by 800. The mark stays inside a circle so that it survives round and square display. |
| YouTube: Video watermark | [YouTube](https://support.google.com/youtube/answer/10456525?hl=en) | page | 2026-12-26 | Square, at least 150 x 150, less than 1 MB. | Margin of 11 pixels. |
| Social feeds: Square post | [Social feeds](https://github.com/bluesky-social/social-app/blob/main/src/lib/constants.ts) | page | 2026-12-26 | Bluesky takes at most 4000 pixels and 2,000,000 bytes per picture; Mastodon allows 16 MB (https://docs.joinmastodon.org/user/posting/). | One square file under the stricter of the two limits. Margin of 40 pixels. |
| Web: Favicon | [Web](https://developers.google.com/search/docs/appearance/favicon-in-search) | page | 2026-12-26 | Square, larger than 48x48 recommended; PNG is among the formats. | Size of 96 by 96, without a margin. |
| Web: Installed app icon | [Web](https://www.w3.org/TR/appmanifest/) | page | 2026-12-26 | A maskable icon keeps a circle with a radius of 40 percent of its size visible. | Size of 512 by 512. |
| Web: Site hero | [Web](https://web.dev/articles/lcp) | page | 2026-12-26 | The largest part of a page should show within 2.5 seconds; no size in pixels. | Size, margin and the limit of 300,000 bytes. |
| GitHub: README header on a phone | [GitHub](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) | page | 2026-12-26 | The picture element can show one of several images. The page speaks of light and dark mode only. | Size, and the choice by width. |
| LinkedIn: Link post | [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a563309/image-specifications-for-your-linkedin-pages-and-career-pages) | page | 2026-12-26 | 1200 x 627. | Margin of 40 pixels. |
| Social feeds: Tall post | [Social feeds](https://github.com/bluesky-social/social-app/blob/main/src/lib/constants.ts) | page | 2026-12-26 | Bluesky takes at most 4000 pixels and 2,000,000 bytes per picture. | Size of 4:5. The name also stays visible when a feed shows only the middle square. |
| Instagram and Facebook: Story | [Instagram and Facebook](https://www.facebook.com/business/ads-guide/update/image/facebook-story/outcome-sales) | index | 2026-12-26 | About 14 percent at the top, 35 percent at the bottom and 6 percent at each side stay free. The page is about ads. | Instagram asks for 20 percent at the bottom; the larger number is used for both. |
| Talks and videos: Title slide | none | none | 2026-12-26 | No service is involved. | Size of 1920 by 1080 and margin of 60 pixels. |
| Docker Hub: Organisation picture | [Docker Hub](https://docs.docker.com/docker-hub/repos/manage/trusted-content/dsos-program/) | page | 2026-12-26 | From 120x120 to 1000x1000, at most 5 MB; stated for verified and sponsored publishers. | The page names nothing for other organisations. |
| Discord: Emoji | [Discord](https://support.discord.com/hc/en-us/articles/360036479811) | index | 2026-12-26 | Up to 128x128, shown at 32x32, below 256 KB. | nothing |
