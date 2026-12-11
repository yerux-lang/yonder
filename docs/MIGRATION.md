# Moving from Yonder 0.8 to 1.0

1. Keep Yerux at 2.1.2, the version used by CI. In your manifest, change the dependency to the released tag.
   To try the candidate first, use the tag shown here.

   ```toml
   [dependencies]
   yonder = { git = "https://github.com/yerux-lang/yonder.git", tag = "v1.0.0-rc1" }
   ```

2. Run `yerux lock --update` and commit the regenerated `yerux.lock`. Run `yerux lock --locked` and `yerux test --native`.
3. Rebuild the headless scene and check output snapshots with the same fonts and rasterizer. Exercise taps,
   keyboard navigation and animation ticks through your host when you support them.
4. If you use the Python watch/bundle tools or a GTK host copied from an example, review those separately
   under the [stability policy](STABILITY.md).

The release candidate keeps the 0.8 Yerux API. State remains in the application. Keep keys stable and
unique among siblings and continue forwarding host events explicitly. The
[Flutter migration guide](FLUTTER_MIGRATION.md) covers the concepts if you are also porting a Flutter app.
