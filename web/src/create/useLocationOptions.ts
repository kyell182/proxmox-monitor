// The locations of the form and what each offers.

import { useEffect, useState } from 'react'
import { fetchLocations, fetchOptions, type Options, type Place } from './createApi'

const message = (failure: unknown) => (failure instanceof Error ? failure.message : 'Onbekende fout')

/** The locations machines can be made at, and what the chosen one offers. */
export function useLocationOptions(wanted: string) {
  const [locations, setLocations] = useState<Place[] | null>(null)
  const [location, setLocation] = useState(wanted)
  const [options, setOptions] = useState<Options | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchLocations()
      .catch(() => [])
      .then((found) => {
        setLocation((current) => (found.some((place) => place.id === current) ? current : (found[0]?.id ?? '')))
        setLocations(found)
      })
  }, [])

  useEffect(() => {
    if (!locations) return
    // A slow answer of the location chosen before must not replace that of this one.
    let isCurrent = true
    setOptions(null)
    setError('')
    fetchOptions(location)
      .then((found) => isCurrent && setOptions(found))
      .catch((failure) => isCurrent && setError(message(failure)))
    return () => { isCurrent = false }
  }, [locations, location])

  return { locations: locations ?? [], location, setLocation, options, error }
}
