# When a page is slow

1. **Describe what people see.** The main content appears late, a press gets a late reaction or things jump as the page loads. Record the address, device, network, sign-in state and whether it was a first or repeat visit.
2. **Measure before changing anything.** Keep data from actual visits (field) and your own runs (lab) in separate columns. For the field, use the 75th percentile for phones and desktops separately. The good thresholds are LCP ≤ 2.5 s, INP ≤ 200 ms and CLS ≤ 0.1. Use them as reference values, or as a release gate when a requirement says so. If visits provide too little field data, record the gap. Some lab tools measure INP for the interactions you try. A load-only run has no interactions to measure, and its TBT gives a hint about responsiveness. Use the same device or slowdown across several runs and report the median. Start first-visit runs with an empty cache and keep repeat-visit cache conditions consistent. [Web Vitals](https://web.dev/articles/vitals) · [Interaction to Next Paint](https://web.dev/articles/inp) · [Total Blocking Time](https://web.dev/articles/tbt)
3. **Main content appears late.** Break down LCP and start with the longest part. Measure again because a different part or element may now determine LCP. [Optimize Largest Contentful Paint](https://web.dev/articles/optimize-lcp#lcp-breakdown)

   | Part | Look at |
   | --- | --- |
   | Time to first byte | Redirects, server work and a missing cache near the user |
   | Resource load delay | An image or font found late, behind a script or style sheet, or loaded lazily |
   | Resource load duration | A large file or a format that could be smaller |
   | Element render delay | A script or style sheet that blocks drawing, or content waiting for data |

4. **Late reaction.** Record the press in the browser's performance panel. Compare input delay, processing duration and presentation delay to find the longest part. If a long task holds up the response, remove, split or move that work. [Interaction to Next Paint](https://web.dev/articles/inp)
5. **Jumps.** Reserve space beforehand for images, embeds and other content that arrives late.
6. **Fonts.** With an empty cache, count the font files and bytes downloaded on a first visit, by kind of page and language. Unicode encodes 11,172 precomposed modern Hangul syllables. Serve a Korean web font in subsets with `unicode-range`, use only the weights the page needs and preload only the files it needs early. Check that names people type still display in the intended font. Compare line counts and layout shifts between the fallback and the final font. [Unicode Standard §3.12, Conjoining Jamo Behavior](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-3/#G24646)
7. **Keep the result.** Record before and after under the same conditions. If a requirement sets a limit, add a check for it.

An online tester such as PageSpeed Insights or WebPageTest receives the address. Use it only for a public page and within the user's permissions.

This method draws on [high-perf-browser](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/high-perf-browser) and [web-typography](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/web-typography) from `wondelai/skills` at commit `b42b7c3fe20682c33d7153d81cfb7eb880394479` (MIT, [LICENSE](https://github.com/wondelai/skills/blob/b42b7c3fe20682c33d7153d81cfb7eb880394479/LICENSE)). It is rewritten for CORTHEX. The copyright is in the plugin's NOTICE. No upstream skill text or code is bundled.
