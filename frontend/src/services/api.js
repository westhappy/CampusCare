import axios from 'axios'

export const api = axios.create({ headers: { Accept: 'application/json' }, timeout: 15000 })
