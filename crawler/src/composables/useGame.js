// Game state: saves, active save, snapshot, action dispatch (with SSE
// streaming for narrator-heavy actions), busy guard, error surface.
import { ref } from 'vue'
import {
  listSaves, createSave, deleteSave, getState, doAction, streamAction,
  getActiveSave, setActiveSave,
} from '../api'

const STREAM_TYPES = new Set(['talk', 'freeform', 'examine'])

export function useGame() {
  const saves = ref([])
  const saveId = ref(getActiveSave())
  const snap = ref(null)
  const busy = ref(false)
  const streamText = ref('')
  const error = ref('')
  const backendUp = ref(true)

  async function refreshSaves() {
    try {
      saves.value = await listSaves()
      backendUp.value = true
    } catch (e) {
      backendUp.value = false
      error.value = e.message
    }
  }

  async function newSave(name) {
    const row = await createSave(name)
    await refreshSaves()
    return row
  }

  async function removeSave(id) {
    await deleteSave(id)
    if (saveId.value === id) {
      saveId.value = null
      setActiveSave(null)
      snap.value = null
    }
    await refreshSaves()
  }

  async function enter(id) {
    saveId.value = id
    setActiveSave(id)
    error.value = ''
    snap.value = await getState(id)
  }

  function quit() {
    saveId.value = null
    setActiveSave(null)
    snap.value = null
  }

  /** Send one action. Streams narrator text when the action type warrants it. */
  async function act(action) {
    if (!saveId.value || busy.value) return
    busy.value = true
    error.value = ''
    streamText.value = ''
    try {
      if (STREAM_TYPES.has(action.type)) {
        try {
          snap.value = await streamAction(saveId.value, action, (chunk) => {
            streamText.value += chunk
          })
        } catch (e) {
          if (e.preEngine) {
            // Backend never saw it (e.g. old server without /stream): retry plain.
            snap.value = await doAction(saveId.value, action)
          } else {
            throw e
          }
        }
      } else {
        snap.value = await doAction(saveId.value, action)
      }
    } catch (e) {
      error.value = e.message
    } finally {
      busy.value = false
      // Keep the streamed text visible briefly as a final feed line.
      setTimeout(() => { streamText.value = '' }, 400)
    }
  }

  return {
    saves, saveId, snap, busy, streamText, error, backendUp,
    refreshSaves, newSave, removeSave, enter, quit, act,
  }
}