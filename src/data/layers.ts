/* The five layers of a built thing, top (the screen in your hand) to bottom
   (the part you can drop on the floor). The order is real, which is why the
   site is allowed to draw them as a stack. Projects declare which layers they
   touch by these keys. */
export const layers = [
  { key: 'app', name: 'App' },
  { key: 'link', name: 'Link' },
  { key: 'firmware', name: 'Firmware' },
  { key: 'board', name: 'Board' },
  { key: 'body', name: 'Body' },
] as const;

export type LayerKey = (typeof layers)[number]['key'];
