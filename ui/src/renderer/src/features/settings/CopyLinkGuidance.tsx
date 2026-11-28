import { Button } from '../../components/ui/Button'

/**
 * MEU-176 `COPY_LINK_GUIDANCE` (D-96): a guidance line with a releases URL as selectable text and
 * a Copy link button. The app has no external-link path, so the URL is never a link and nothing
 * opens; the button only puts the URL on the clipboard. Used by the eSpeak NG and runtime rows.
 */
export function CopyLinkGuidance({
  text,
  url,
  guidanceTestId,
  copyTestId,
}: {
  text: string
  url: string
  guidanceTestId: string
  copyTestId: string
}): React.JSX.Element {
  return (
    <div data-testid={guidanceTestId} className="flex min-w-0 flex-col gap-1 text-xs text-fg-muted">
      <span>{text}</span>
      <div className="flex min-w-0 items-center gap-2">
        <span className="min-w-0 truncate font-mono select-all">{url}</span>
        <Button
          data-testid={copyTestId}
          type="button"
          variant="ghost"
          size="sm"
          onClick={() => {
            void window.api.writeClipboardText(url)
          }}
        >
          Copy link
        </Button>
      </div>
    </div>
  )
}
