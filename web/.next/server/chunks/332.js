"use strict";
exports.id = 332;
exports.ids = [332];
exports.modules = {

/***/ 332:
/***/ ((__unused_webpack_module, exports, __webpack_require__) => {

var __webpack_unused_export__;

__webpack_unused_export__ = ({
    value: true
});
__webpack_unused_export__ = wait;
__webpack_unused_export__ = error;
__webpack_unused_export__ = warn;
__webpack_unused_export__ = ready;
__webpack_unused_export__ = info;
__webpack_unused_export__ = event;
__webpack_unused_export__ = void 0;
var _chalk = _interopRequireDefault(__webpack_require__(242));
function _interopRequireDefault(obj) {
    return obj && obj.__esModule ? obj : {
        default: obj
    };
}
const prefixes = {
    wait: _chalk.default.cyan('wait') + '  -',
    error: _chalk.default.red('error') + ' -',
    warn: _chalk.default.yellow('warn') + '  -',
    ready: _chalk.default.green('ready') + ' -',
    info: _chalk.default.cyan('info') + '  -',
    event: _chalk.default.magenta('event') + ' -'
};
__webpack_unused_export__ = prefixes;
function wait(...message) {
    console.log(prefixes.wait, ...message);
}
function error(...message) {
    console.error(prefixes.error, ...message);
}
function warn(...message) {
    console.warn(prefixes.warn, ...message);
}
function ready(...message) {
    console.log(prefixes.ready, ...message);
}
function info(...message) {
    console.log(prefixes.info, ...message);
}
function event(...message) {
    console.log(prefixes.event, ...message);
}

//# sourceMappingURL=log.js.map

/***/ })

};
;