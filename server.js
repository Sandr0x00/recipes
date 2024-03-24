#!/usr/bin/env node

/* global require, __dirname */

import { handler } from './build/handler.js';
import { env } from './build/env.js';
import polka from 'polka';
import compression from '@polka/compression';

const app = polka();

const port = env('PORT', '8082');

app.use(compression());
app.use((req, res, next) => {
    setHeaders(res);
    next();
})
app.use(handler);

app.listen(port, '0.0.0.0', (err) => {
    if (err) {
        return console.log('something bad happened', err);
    }
    console.log(`Server is listening on ${port}`);
});

function setHeaders(res) {
    res.setHeader('X-XSS-Protection', '1; mode=block');
    res.setHeader('X-Frame-Options', 'deny');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Strict-Transport-Security', 'max-age=31536000; includeSubDomains; preload');
    res.setHeader('Content-Security-Policy',
        'default-src \'none\';'
        + 'img-src \'self\';'
        + 'style-src \'self\' \'unsafe-inline\';'
        + 'script-src \'self\' \'unsafe-inline\';'
        + 'font-src \'self\';'
        + 'connect-src \'self\';'
        + 'frame-ancestors \'none\';');
    res.setHeader('X-Permitted-Cross-Domain-Policies', 'none');
    res.setHeader('Referrer-Policy', 'strict-origin');
    res.setHeader('Permissions-Policy', 'camera=(), display-capture=(), fullscreen=(), geolocation=(), microphone=(), web-share=()');
}